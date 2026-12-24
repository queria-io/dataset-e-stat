"""国勢調査 小地域(町丁・字等)統計取得 (searchKind=2 + getStatsData)。

小地域統計は getStatsList のデフォルト(searchKind=1)では返らない。searchKind=2
を指定して都道府県別の statsDataId を動的に収集し、各 ID を getStatsData で取得する。
47 都道府県を 1 テーブルにまとめ、更新日が変わった統計表の行だけを入れ替える
(shared/ingest.py)。令和2年の表の area コードは境界データ
small_area の key_code と同一体系で、key_code = area で結合できる。平成27年の表は
平成27年のコードで、境界やコードが変わった地域では一致しない。
"""

import logging
from pathlib import Path

from estat_api_dlt_helper import EstatApiClient, parse_response

from pipelines import EstatStatus
from pipelines.loaded_tables import updated_date

# TABLE_INF の COLLECT_AREA 欠落に対応する互換パッチ。import した時点で当たる。
from pipelines import estat_compat  # noqa: F401
from pipelines.ssds import drop_stat_inf
from shared.ingest import ingest, working_catalog, write_batches

logger = logging.getLogger(__name__)

# 国勢調査(政府統計コード)
CENSUS_STATS_CODE = "00200521"
# 取り込む調査年の既定値 (令和2年国勢調査)。表ごとに survey_year で変えられる
SURVEY_YEAR = 2020

# 取り込む小地域統計表。title_prefix は統計表名から末尾の都道府県名を除いた接頭辞。
# survey_year を省いた表は令和2年 (SURVEY_YEAR)。
# どの表も次元は cat01(主分類)・cat02(秘匿・合算区分)・area。
SMALL_AREA_TABLES = [
    {
        "name": "census_small_area_age",
        "title_prefix": "年齢（５歳階級、４区分）別、男女別人口",
    },
    {
        "name": "census_small_area_age_2015",
        "title_prefix": "年齢（５歳階級、４区分）別、男女別人口",
        "survey_year": 2015,
    },
    {
        "name": "census_small_area_household",
        "title_prefix": "世帯の家族類型別一般世帯数",
    },
    {
        "name": "census_small_area_industry",
        "title_prefix": "産業（大分類）別及び従業上の地位別就業者数",
    },
    {
        "name": "census_small_area_housing",
        "title_prefix": "住宅の所有の関係別一般世帯数",
    },
    {
        "name": "census_small_area_household_size",
        "title_prefix": "世帯人員別一般世帯数",
    },
    {
        "name": "census_small_area_building_type",
        "title_prefix": "住宅の建て方別世帯数",
    },
    {
        "name": "census_small_area_economic_type",
        "title_prefix": "世帯の経済構成別一般世帯数",
    },
]


def fetch_small_area_ids(
    app_id: str, title_prefix: str, survey_year: int = SURVEY_YEAR
) -> dict[str, str | None]:
    """指定表題の国勢調査小地域統計表 ID を都道府県分収集する。

    Args:
        app_id: e-Stat API アプリケーション ID。
        title_prefix: 統計表名の接頭辞(都道府県名を除いた表題)。
            例: "年齢（５歳階級、４区分）別、男女別人口"
        survey_year: 国勢調査の調査年。

    Returns:
        条件に合致する statsDataId と e-Stat の更新日 (通常 47 件)。
    """
    client = EstatApiClient(app_id=app_id, timeout=300)
    result = client.get_stats_list(
        statsCode=CENSUS_STATS_CODE,
        searchKind=2,
        surveyYears=survey_year,
    )
    stats_list = result.get("GET_STATS_LIST", {})
    status = stats_list.get("RESULT", {}).get("STATUS")
    if status not in (EstatStatus.OK, EstatStatus.PARTIAL):
        error_msg = stats_list.get("RESULT", {}).get("ERROR_MSG", "Unknown error")
        raise RuntimeError(f"small_area: API error (status {status}): {error_msg}")

    tables = stats_list.get("DATALIST_INF", {}).get("TABLE_INF", [])
    if isinstance(tables, dict):
        tables = [tables]

    ids: dict[str, str | None] = {}
    for t in tables:
        if str(t.get("SMALL_AREA")) != "1":
            continue
        title = t.get("TITLE")
        if isinstance(title, dict):
            title = title.get("$")
        if title and str(title).startswith(title_prefix):
            ids[t["@id"]] = updated_date(t)

    logger.info(f"small_area: {len(ids)} tables for '{title_prefix}'")
    return ids


def fetch_table(app_id: str, stats_data_id: str, out: Path) -> None:
    """統計表 1 つ (1 都道府県分) を out に Parquet で書く。"""
    client = EstatApiClient(app_id=app_id, timeout=300)
    try:
        pages = client.get_stats_data_generator(stats_data_id)
        write_batches((drop_stat_inf(parse_response(page)) for page in pages), out)
    finally:
        client.close()


def drop_tables_without_unit(con, names: list[str]) -> None:
    """_unit 列の無い表を消し、全部の統計表から作り直す。

    移行用: 公開中のバージョンの表にすべて _unit 列が付いた後の最初の変更で消す。
    """
    columns = con.execute(
        "SELECT table_name, bool_or(column_name = '_unit') FROM information_schema.columns "
        "WHERE table_catalog = 'e_stat' AND table_schema = '_source' GROUP BY ALL"
    ).fetchall()
    for name in {name for name, has_unit in columns if not has_unit} & set(names):
        logger.info(f"  {name}: _unit 列が無いので作り直す")
        con.execute(f'DROP TABLE e_stat._source."{name}"')


def load_small_area(app_id: str, refresh: bool = False) -> None:
    """更新日が変わった統計表だけを取得し、行を入れ替える。refresh なら全部を取り直す。"""
    with working_catalog("e_stat") as con:
        drop_tables_without_unit(con, [spec["name"] for spec in SMALL_AREA_TABLES])
        for spec in SMALL_AREA_TABLES:
            tables = fetch_small_area_ids(app_id, spec["title_prefix"], spec.get("survey_year", SURVEY_YEAR))
            ingest(
                f"e_stat._source.{spec['name']}",
                tables,
                lambda sid, out: fetch_table(app_id, sid, out),
                refresh=refresh,
                con=con,
            )

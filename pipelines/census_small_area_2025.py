"""令和7年国勢調査 小地域集計（町丁・字等）の取得。

統計表データベース（API）には無く、e-Stat のファイル一覧で都道府県ごとの CSV が配られる。一覧から
統計表 8 つ × 47 都道府県のファイル ID と公開（更新）日を読み、変わった都道府県の行だけを入れ替える
(shared/ingest.py)。元表は CSV の列のまま横持ちで持ち、縦持ちにするのは dbt の stg で行う。
"""

import csv
import io
import logging
import re
import time
from pathlib import Path

import pyarrow as pa

from shared.fetch import fetch
from shared.ingest import ingest, working_catalog, write_batches

logger = logging.getLogger(__name__)

PAGE = (
    "https://www.e-stat.go.jp/stat-search/files?toukei=00200521&tstat=000001230925"
    "&tclass1=000001230926&tclass2=000001250569&layout=dataset"
)
DOWNLOAD = "https://www.e-stat.go.jp/stat-search/file-download"
USER_AGENT = "dataset-e-stat"
# 続けて読むときの間隔（秒）と、同時に取得するファイルの数
INTERVAL = 1
WORKERS = 4

# 統計表の番号 → _source の表の名前
TABLES = {
    "1-2": "census_2025_small_area_population",
    "2": "census_2025_small_area_nationality",
    "3": "census_2025_small_area_age",
    "5-1": "census_2025_small_area_household_type",
    "5-2": "census_2025_small_area_household_size",
    "6-1": "census_2025_small_area_household",
    "7-1": "census_2025_small_area_housing",
    "8-1": "census_2025_small_area_building_type",
}
PREFECTURES = {f"{code:02}" for code in range(1, 48)}

ARTICLE = re.compile(r"<article\b[^>]*\bstat-resource_list-item-dataset\b[^>]*>(.*?)</article>", re.DOTALL)
PAGINATION = re.compile(r'class="stat-paginate-index[^"]*"\s*>(\d+)/(\d+)ページ')
PREFECTURE = re.compile(r"/\s*(\d{2})：")
PARTS = re.compile(r'<span class="stat-separator">([^<]+)</span>')
UPDATED = re.compile(r"公開（更新）日(?:&nbsp;|\s)*</span>\s*(\d{4}-\d{2}-\d{2})")
FILE = re.compile(r'file-download\?statInfId=(\d{12})(?:&amp;|&)fileKind=1"')

# 地域を表す列。これより後ろの列が値
CITY_CODE = "市区町村コード"
LAST_AREA_COLUMN = "字・丁目名"


def parse_page(html: str, page: int) -> tuple[dict[tuple[str, str], tuple[str, str]], int]:
    """一覧の 1 ページから (統計表の番号, 都道府県コード) → (ファイル ID, 公開日) と、最後のページ番号を返す。"""
    articles = ARTICLE.findall(html)
    pagination = set(PAGINATION.findall(html))
    if not articles or len(pagination) != 1:
        raise ValueError(f"e-Stat のファイル一覧 {page} ページ目の構造が想定と違う")
    current, last = map(int, pagination.pop())
    if current != page:
        raise ValueError(f"e-Stat のファイル一覧のページが進まない: 要求 {page}、応答 {current}/{last}")

    def entry(article: str):
        prefecture, updated, file = (p.search(article) for p in (PREFECTURE, UPDATED, FILE))
        parts = PARTS.findall(article)
        if not (prefecture and updated and file and len(parts) >= 3):
            raise ValueError(f"e-Stat のファイル一覧 {page} ページ目に読めない項目がある: {parts}")
        return (parts[1].strip(), prefecture[1]), (file[1], updated[1])

    return dict(map(entry, articles)), last


def fetch_files() -> dict[tuple[str, str], tuple[str, str]]:
    """一覧の全ページを読み、取り込む統計表のファイルを返す。47 都道府県がそろわなければ止まる。"""
    files, page, last = {}, 1, 1
    while page <= last:
        entries, last = parse_page(fetch(f"{PAGE}&page={page}", user_agent=USER_AGENT).decode(), page)
        files |= entries
        page += 1
        time.sleep(INTERVAL)
    for number in TABLES:
        missing = PREFECTURES - {prefecture for table, prefecture in files if table == number}
        if missing:
            raise ValueError(f"令和7年国勢調査 小地域集計 第{number}表のファイルが無い都道府県: {sorted(missing)}")
    return files


def parse_csv(content: bytes) -> pa.Table:
    """CSV を、見出しを「表章事項_分類」の列名にした表にする。値は文字列のまま。

    1 列目は行番号。見出しは「市区町村コード」のある行で、その上の行に値の表章事項（人口、世帯数など）がある。
    """
    rows = [row[1:] for row in csv.reader(io.StringIO(content.decode("cp932")))]
    header = next(i for i, row in enumerate(rows) if CITY_CODE in row)
    first_value = rows[header].index(LAST_AREA_COLUMN) + 1
    names = rows[header][:first_value] + [
        measure if label == "-" else f"{measure}_{label}"
        for measure, label in zip(rows[header - 1][first_value:], rows[header][first_value:], strict=True)
    ]
    if len(set(names)) != len(names):
        raise ValueError(f"CSV の見出しが重複している: {names}")
    columns = zip(*rows[header + 1 :], strict=True)
    return pa.table({name: pa.array(column, pa.string()) for name, column in zip(names, columns, strict=True)})


def fetch_table(stat_inf_id: str, out: Path) -> None:
    content = fetch(f"{DOWNLOAD}?statInfId={stat_inf_id}&fileKind=1", user_agent=USER_AGENT)
    write_batches([parse_csv(content)], out)
    time.sleep(INTERVAL)


def load_small_area_2025(refresh: bool = False) -> None:
    """ファイルか公開日が変わった都道府県だけを取得し、行を入れ替える。refresh なら全部を取り直す。"""
    files = fetch_files()
    with working_catalog("e_stat") as con:
        for number, name in TABLES.items():
            units = {pref: file for (table, pref), file in sorted(files.items()) if table == number}
            ingest(
                f"e_stat._source.{name}",
                {pref: f"{file_id} {updated}" for pref, (file_id, updated) in units.items()},
                lambda pref, out, units=units: fetch_table(units[pref][0], out),
                refresh=refresh,
                workers=WORKERS,
                con=con,
            )

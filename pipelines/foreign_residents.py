"""e-Stat 在留外国人統計の都道府県別テーブルデータ (T1)。"""

import logging
import os
import re
import unicodedata
from datetime import date
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.error import HTTPError

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq
from openpyxl import load_workbook

from pipelines import source_file
from pipelines.prefectures import PREFECTURES
from scripts import foreign_residents_catalog as catalog

logger = logging.getLogger("pipelines")

REQUIRED_HEADERS = {
    "国籍・地域",
    "在留資格",
    "性別",
    "年齢",
    "都道府県",
    "在留外国人数",
}
AGE_GROUP_HEADER = "年齢（５歳階級）"
PREFECTURE_NAMES = {
    f"{code:02}": name
    for code, name in enumerate((*PREFECTURES, "未定・不詳"), start=1)
}
SEX_LABELS = {"1": "男", "2": "女", "3": "その他"}

SCHEMA = pa.schema(
    [
        ("as_of_date", pa.date32()),
        ("prefecture_code", pa.string()),
        ("prefecture_name", pa.string()),
        ("nationality_code", pa.string()),
        ("nationality_name", pa.string()),
        ("residence_status_code", pa.string()),
        ("residence_status_name", pa.string()),
        ("sex_code", pa.string()),
        ("sex", pa.string()),
        ("age", pa.int32()),
        ("resident_count", pa.int64()),
        ("source_sha256", pa.string()),
    ]
)


def periods(spec: dict) -> list[tuple[date, dict]]:
    """初回から取込対象の末期まで、全半期の確認済み配布物を要求する。"""
    last = date.fromisoformat(str(spec["through_period"]))
    entries = {
        date.fromisoformat(str(key)): entry for key, entry in spec["periods"].items()
    }
    expected = []
    period = catalog.FIRST_PERIOD
    while period <= last:
        expected.append(period)
        period = (
            date(period.year, 12, 31)
            if period.month == 6
            else date(period.year + 1, 6, 30)
        )
    if not expected or expected[-1] != last or set(entries) != set(expected):
        raise ValueError(
            "T1 の配布一覧には 2024年6月末から指定の半期末までの全期が必要"
        )
    for period, entry in entries.items():
        for field, pattern in (
            ("stat_infid", r"[0-9]{12}"),
            ("sha256", r"[a-f0-9]{64}"),
        ):
            value = entry[field]
            if not isinstance(value, str) or not re.fullmatch(pattern, value):
                raise ValueError(f"{period}: {field} の形式が不正")
        if date.fromisoformat(str(entry["published_on"])) < period:
            raise ValueError(f"{period}: published_on が半期末より前")
        if type(entry.get("archived", False)) is not bool:
            raise ValueError(f"{period}: archived は真偽値で指定する")
    if len({entry["stat_infid"] for entry in entries.values()}) != len(entries):
        raise ValueError("T1 の統計表ファイル ID が重複")
    if max(str(entry["published_on"]) for entry in entries.values()) != str(
        spec["catalog_modified_date"]
    ):
        raise ValueError(
            "catalog_modified_date は T1 の published_on の最大日付にそろえる"
        )
    return [(period, entries[period]) for period in expected]


@lru_cache(maxsize=512)
def _code_label(raw: object, pattern: str, separator: str) -> tuple[str, str]:
    code, _, label = raw.partition(separator) if isinstance(raw, str) else ("", "", "")
    if not re.fullmatch(pattern, code) or not label.strip():
        raise ValueError(f"コードと名称を読めない: {raw!r}")
    return code, label


@lru_cache(maxsize=256)
def _age(raw: object, age_group: object) -> int:
    if raw == "80歳以上":
        age = 80
    elif isinstance(raw, str) and re.fullmatch(r"[0-7]?[0-9]歳", raw):
        age = int(raw[:-1])
    else:
        raise ValueError(f"年齢を読めない: {raw!r}")
    if age_group is not None:
        lower = age // 5 * 5
        label = "80歳以上" if age == 80 else f"{lower}~{lower + 4}歳"
        expected = f"{age // 5 + 1:02}_{label}"
        if unicodedata.normalize("NFKC", str(age_group)) != expected:
            raise ValueError(f"年齢と5歳階級の組が想定と違う: {raw!r}, {age_group!r}")
    return age


def _record(cells: dict) -> tuple:
    nationality_code, nationality_name = _code_label(
        cells["国籍・地域"], r"0[1-7]_[0-9]{3}", "："
    )
    status_code, status_name = _code_label(cells["在留資格"], r"[0-9]{2}", "：")
    sex_code, sex = _code_label(cells["性別"], r"[1-3]", ":")
    if SEX_LABELS[sex_code] != sex:
        raise ValueError(f"性別のコードと名称が一致しない: {cells['性別']!r}")
    prefecture_code, prefecture_name = _code_label(cells["都道府県"], r"[0-9]{2}", "：")
    if PREFECTURE_NAMES.get(prefecture_code) != prefecture_name:
        raise ValueError(f"都道府県のコードと名称が想定と違う: {cells['都道府県']!r}")
    age_group = cells.get(AGE_GROUP_HEADER)
    if AGE_GROUP_HEADER in cells and age_group is None:
        raise ValueError("年齢（５歳階級）が空欄")
    age = _age(cells["年齢"], age_group)
    count = cells["在留外国人数"]
    if type(count) is not int or count <= 0:
        raise ValueError(f"在留外国人数が正の整数ではない: {count!r}")
    return (
        prefecture_code,
        prefecture_name,
        nationality_code,
        nationality_name,
        status_code,
        status_name,
        sex_code,
        sex,
        age,
        count,
    )


def parse_t1(path: Path, period: date, entry: dict) -> pa.Table:
    """原表の1セルを1行にし、半期ごとにキーと人数を検証する。"""
    workbook = load_workbook(path, read_only=True, data_only=True)
    columns = [[] for _ in SCHEMA]
    seen = set()
    prefectures = set()
    sheet_name = f"令和{period.year - 2018}年{period.month}月末"
    try:
        sheets = [
            sheet
            for sheet in workbook.worksheets
            if unicodedata.normalize("NFKC", sheet.title) == sheet_name
        ]
        if len(sheets) != 1:
            raise ValueError(f"{period}: T1 のデータシートが {len(sheets)} 枚")
        rows = sheets[0].values
        header = next(rows, ())
        expected = (
            REQUIRED_HEADERS
            if period == catalog.FIRST_PERIOD
            else REQUIRED_HEADERS | {AGE_GROUP_HEADER}
        )
        if len(header) != len(expected) or set(header) != expected:
            raise ValueError(f"{period}: T1 の列見出しが想定と違う: {header!r}")
        for row_number, row in enumerate(rows, start=2):
            try:
                record = _record(dict(zip(header, row, strict=True)))
            except ValueError as error:
                raise ValueError(
                    f"{period}: T1 の {row_number} 行目: {error}"
                ) from error
            prefecture, _, nationality, _, status, _, sex, _, age, _ = record
            key = (prefecture, nationality, status, sex, age)
            if key in seen:
                raise ValueError(
                    f"{period}: T1 の {row_number} 行目でキーが重複: {key}"
                )
            seen.add(key)
            prefectures.add(prefecture)
            for column, value in zip(
                columns, (period, *record, entry["sha256"]), strict=True
            ):
                column.append(value)
    finally:
        workbook.close()

    if missing := PREFECTURE_NAMES.keys() - prefectures:
        raise ValueError(f"{period}: T1 に無い都道府県コード: {sorted(missing)}")
    if len(seen) != entry["rows"] or sum(columns[-2]) != entry["total"]:
        raise ValueError(
            f"{period}: T1 の行数または第1表との人数照合が不一致: {len(seen)} 行、{sum(columns[-2])} 人"
        )
    return pa.Table.from_arrays(columns, schema=SCHEMA)


def _paths(spec: dict, cache_path) -> tuple[Path, Path]:
    paths = {table["name"]: cache_path(table) for table in spec["tables"]}
    return paths["foreign_residents_prefecture"], paths["foreign_residents_source_file"]


def _download_url(infid: str) -> str:
    return f"{catalog.DOWNLOAD}?statInfId={infid}&fileKind=0"


def fetch_local(_app_id: str | None, spec: dict, cache_path) -> None:
    """公式一覧を照合し、保全指定のない期を毎回ダウンロードする。"""
    entries = periods(spec)
    if changes := catalog.changes(spec, catalog.releases()):
        raise ValueError(
            "T1 の公式配布一覧と設定が異なる。CONTRIBUTING.md の更新手順を確認:\n"
            + "\n".join(changes)
        )
    data, ledger = _paths(spec, cache_path)
    data.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=data.parent) as directory:
        work = Path(directory)
        staged_data = work / data.name
        staged_ledger = work / ledger.name
        fetched = []
        with pq.ParquetWriter(staged_data, SCHEMA) as writer:
            for period, entry in entries:
                if entry.get("archived", False):
                    continue
                stat_infid = entry["stat_infid"]
                path = work / f"{period}.xlsx"
                try:
                    file = source_file.fetch(
                        _download_url(stat_infid),
                        path,
                        [],
                        f"{catalog.PAGE}&layout=dataset&stat_infid={stat_infid}",
                    )
                except HTTPError as error:
                    if error.code != 404:
                        raise
                    raise ValueError(
                        f"{period}: T1 を再試行しても取得できない。取り込み済みの期は archived で保全できる"
                    ) from error
                if file["sha256"] != entry["sha256"]:
                    raise ValueError(
                        f"{period}: T1 の SHA-256 が配布一覧の値と違う: {file['sha256']}"
                    )
                part = parse_t1(path, period, entry)
                writer.write_table(part)
                fetched.append(file)
                path.unlink()
                logger.info("  %s: %s 行、%s 人", period, part.num_rows, entry["total"])
        source_file.write(staged_ledger, fetched, [])
        staged_ledger.replace(ledger)
        staged_data.replace(data)


def _summary(con, relation: str, params: list) -> dict:
    return {
        (period, digest): (rows, total)
        for period, digest, rows, total in con.execute(
            f"SELECT as_of_date, source_sha256, count(*), sum(resident_count) "
            f"FROM {relation} GROUP BY as_of_date, source_sha256",
            params,
        ).fetchall()
    }


def validate_local(spec: dict, cache_path) -> None:
    """ロード前に取得分と保全期のデータ・出典が揃っていることを確認する。"""
    entries = periods(spec)
    data, ledger = _paths(spec, cache_path)
    active = [
        (period, entry) for period, entry in entries if not entry.get("archived", False)
    ]
    archived = [
        (period, entry) for period, entry in entries if entry.get("archived", False)
    ]
    with duckdb.connect() as con:
        cached = _summary(con, "read_parquet(?)", [str(data)])
        files = set(
            con.execute(
                "SELECT url, sha256 FROM read_parquet(?)", [str(ledger)]
            ).fetchall()
        )
        expected = {
            (period, entry["sha256"]): (entry["rows"], entry["total"])
            for period, entry in active
        }
        expected_files = {
            (_download_url(entry["stat_infid"]), entry["sha256"]) for _, entry in active
        }
        if cached != expected or files != expected_files:
            raise ValueError(
                "T1 の取得済み Parquet が local_tables.yml と一致しない。先に fetch を実行する"
            )
        _validate_catalog(con, archived)


def _validate_catalog(con, entries: list[tuple[date, dict]]) -> None:
    if not entries:
        return
    working = Path(os.environ["FDL_WORKING"])
    existing, files = {}, set()
    if working.exists():
        source_file.attach_working_catalog(con)
        tables = {
            name
            for (name,) in con.execute(
                "SELECT table_name FROM information_schema.tables "
                "WHERE table_catalog = 'previous' AND table_schema = '_source'"
            ).fetchall()
        }
        if "foreign_residents_prefecture" in tables:
            existing = _summary(
                con, "previous._source.foreign_residents_prefecture", []
            )
        if "foreign_residents_source_file" in tables:
            files = set(
                con.execute(
                    "SELECT url, sha256 FROM previous._source.foreign_residents_source_file"
                ).fetchall()
            )
    for period, entry in entries:
        digest = entry["sha256"]
        actual = {
            sha: counts for (day, sha), counts in existing.items() if day == period
        }
        if (
            actual == {digest: (entry["rows"], entry["total"])}
            and (_download_url(entry["stat_infid"]), digest) in files
        ):
            continue
        if entry.get("archived", False):
            raise ValueError(
                f"{period}: archived で保全する T1 の明細または出典が作業カタログに無いか一致しない。"
                "初回ロードには配布ファイルが必要。配布終了時は取り込み済みカタログを使う"
            )
        raise ValueError(
            f"{period}: 作業カタログの T1 の明細または出典が今回の取得分と一致しない。load を再実行する"
        )


def validate_loaded(spec: dict) -> None:
    """dlt の再試行も含め、今回の全期が揃ってから dbt へ進む。"""
    with duckdb.connect() as con:
        _validate_catalog(con, periods(spec))

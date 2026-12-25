"""中間年経済構造統計（試算値）の事業所に関する集計 第1-2表を取る。

総務省統計局が事業所母集団データベースの年次フレームから試行的に集計した結果。
産業（大分類）・経営組織（5区分）別の事業所数・従業者数・常用雇用者数を、全国・都道府県・
市区町村ごとに持つ。e-Stat のデータベースに無く、統計局のページで Excel が配られる。

load_local.py の fetcher (local_tables.yml の business_register)。年ごとの Excel の URL と
更新日は scripts/business_register_catalog.py が公表ページから読む。

https://www.stat.go.jp/info/kenkyu/jsdb/register_index.html
"""

import io
import logging

import openpyxl
import pyarrow as pa
import pyarrow.parquet as pq

from scripts import business_register_catalog as catalog
from shared.fetch import fetch

logger = logging.getLogger("pipelines")

TABLE = "business_register_establishment"
TITLE = "第１－２表"
KEYS = ("地域識別コード", "地域区分", "階層", "産業大分類", "産業大分類")
ORGANIZATIONS = (
    "0_総数",
    "1_民営",
    "11_個人",
    "12_法人",
    "121_会社",
    "122_会社以外の法人",
    "13_法人でない団体",
    "2_国、地方公共団体",
)
MEASURES = ("事業所数", "従業者数", "従業者数_うち常用雇用者")
# 数でないセル。- は該当数字なし、X は秘匿、... は集計範囲外
MARKS = {"-", "X", "..."}
# 見出しは 8 行。1・2 行目が表題、5 行目が経営組織、6 行目が項目、8 行目が地域と産業の見出し
HEADER_ROWS = 8

SCHEMA = pa.schema(
    [
        ("year", pa.int32()),
        ("area_kind", pa.string()),
        ("area", pa.string()),
        ("industry_depth", pa.string()),
        ("industry_code", pa.string()),
        ("industry", pa.string()),
        ("organization", pa.string()),
        # セルのまま持つ (数は文字列にする)。stg で数にする
        ("establishments", pa.string()),
        ("employees", pa.string()),
        ("regular_employees", pa.string()),
        ("source_url", pa.string()),
        ("page_url", pa.string()),
    ]
)


def _cell(value, where: str) -> str:
    if isinstance(value, int) and not isinstance(value, bool):
        return str(value)
    if value in MARKS:
        return value
    raise ValueError(f"{where}: 数でも記号でもないセル {value!r}")


def parse(body: bytes, year: int, url: str, page_url: str) -> list[dict]:
    """Excel を、地域 × 産業 × 経営組織ごとの行にする。様式が変わっていたら止まる。"""
    sheet = openpyxl.load_workbook(io.BytesIO(body), read_only=True).worksheets[0]
    rows = list(sheet.iter_rows(values_only=True))
    head, data = rows[:HEADER_ROWS], rows[HEADER_ROWS:]
    width = len(KEYS) + len(ORGANIZATIONS) * len(MEASURES)
    expected = [o for o in ORGANIZATIONS for _ in MEASURES], list(MEASURES) * len(ORGANIZATIONS)
    if (
        len(head) < HEADER_ROWS
        or TITLE not in str(head[1][0])
        or tuple(head[7][: len(KEYS)]) != KEYS
        or [list(head[i][len(KEYS) : width]) for i in (4, 5)] != list(expected)
    ):
        raise ValueError(f"{url}: 第1-2表の見出しが想定と違う")

    parsed, seen = [], set()
    for number, row in enumerate(data, HEADER_ROWS + 1):
        if all(v is None for v in row):
            continue
        area_kind, area, depth, industry_code, industry = (str(v) for v in row[: len(KEYS)])
        where = f"{url} {number} 行目"
        if not industry.startswith(industry_code + "_") or "_" not in area:
            raise ValueError(f"{where}: 地域か産業のセルが想定と違う ({area!r}, {industry!r})")
        if (area, industry_code) in seen:
            raise ValueError(f"{where}: 同じ地域と産業の行が 2 つある ({area}, {industry_code})")
        seen.add((area, industry_code))
        for i, organization in enumerate(ORGANIZATIONS):
            values = row[len(KEYS) + i * len(MEASURES) : len(KEYS) + (i + 1) * len(MEASURES)]
            establishments, employees, regular = (_cell(v, where) for v in values)
            parsed.append(
                {
                    "year": year,
                    "area_kind": area_kind,
                    "area": area,
                    "industry_depth": depth,
                    "industry_code": industry_code,
                    "industry": industry,
                    "organization": organization,
                    "establishments": establishments,
                    "employees": employees,
                    "regular_employees": regular,
                    "source_url": url,
                    "page_url": page_url,
                }
            )
    if not parsed:
        raise ValueError(f"{url}: 行が無い")
    return parsed


def fetch_local(app_id: str, spec: dict, cache_path) -> None:
    """load_local.py の fetch。Excel を取り、cache_path(表) の Parquet を書く。

    取得した Excel は Parquet と同じ場所の files/ に残し、次の回はそこから読む。
    """
    del app_id  # e-Stat の API は使わない
    found = catalog.releases()
    modified = catalog.modified_date(found)
    if modified != str(spec["catalog_modified_date"]):
        raise SystemExit(
            f"Excel の更新日 {modified} が local_tables.yml の "
            f"{spec['catalog_modified_date']} と違う。yml を直してから取り直す"
        )
    (table,) = (t for t in spec["tables"] if t["name"] == TABLE)
    out = cache_path(table)
    if out.exists():
        logger.info(f"  {TABLE}: 取得済み")
        return
    files = out.parent / "files" / modified
    files.mkdir(parents=True, exist_ok=True)
    parts = []
    for release in found:
        path = files / release["url"].rsplit("/", 1)[1]
        if not path.exists():
            # 書き終えてから名前を付ける。途中で止まった壊れたファイルを次の回に読まない
            tmp_file = path.with_suffix(".xlsx.tmp")
            tmp_file.write_bytes(fetch(release["url"], user_agent=catalog.USER_AGENT))
            tmp_file.rename(path)
        parsed = parse(path.read_bytes(), release["year"], release["url"], release["page_url"])
        logger.info(f"  {TABLE} {release['year']}年: {len(parsed)} 行")
        parts.append(pa.Table.from_pylist(parsed, schema=SCHEMA))
    merged = pa.concat_tables(parts)
    tmp = out.with_suffix(".parquet.tmp")
    pq.write_table(merged, tmp)
    tmp.rename(out)
    logger.info(f"  {TABLE}: {merged.num_rows} 行")

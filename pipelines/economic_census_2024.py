"""令和6年経済センサス‐基礎調査 甲調査 参考表 第3表を取る。

民営事業所の事業所数・従業者数・売上（収入）金額を、産業（大分類）・経営組織（3区分）別に、
全国・都道府県・市区町村ごとに持つ。雇用者のいない個人経営の事業所を含む。統計表データベース
（API）に無く、e-Stat のファイル（Excel）で配られる。

load_local.py の fetcher (local_tables.yml の economic_census_2024)。1 回だけの調査なので、
ファイルの ID と SHA-256 を local_tables.yml に書き、違うファイルが返ったら止まる。

https://www.e-stat.go.jp/stat-search/files?stat_infid=000040389374
"""

import hashlib
import io
import logging

import openpyxl
import pyarrow as pa
import pyarrow.parquet as pq

from shared.fetch import fetch

logger = logging.getLogger("pipelines")

DOWNLOAD = "https://www.e-stat.go.jp/stat-search/file-download?statInfId={}&fileKind=0"
USER_AGENT = "dataset-e-stat"
TITLE = "第３表"
HEADER = ("地域識別コード", "地域区分", "産業大分類", "経営組織")
MEASURES = ("事業所数", "従業者数", "売上（収入）金額")
# 数でないセル。- は該当数字なし、X は秘匿、... は集計していない
MARKS = {"-", "X", "..."}
# 見出しは 12 行。2 行目が表題、10 行目が項目、12 行目が地域・産業・経営組織の見出し
HEADER_ROWS = 12

COLUMNS = ("area_kind", "area", "industry", "organization", "establishments", "employees", "sales_million_yen", "source_url")
SCHEMA = pa.schema([(name, pa.string()) for name in COLUMNS])


def _cell(value, where: str) -> str:
    if isinstance(value, int) and not isinstance(value, bool):
        return str(value)
    if value in MARKS:
        return value
    raise ValueError(f"{where}: 数でも記号でもないセル {value!r}")


def parse(body: bytes, url: str) -> list[dict]:
    """Excel を、地域 × 産業 × 経営組織ごとの行にする。様式が違えば止まる。"""
    sheet = openpyxl.load_workbook(io.BytesIO(body), read_only=True).worksheets[0]
    rows = list(sheet.iter_rows(values_only=True, max_col=7))
    head, data = rows[:HEADER_ROWS], rows[HEADER_ROWS:]
    if (
        len(head) < HEADER_ROWS
        or not str(head[1][0]).startswith(TITLE)
        or tuple(head[9][4:7]) != MEASURES
        or tuple(head[11][:4]) != HEADER
    ):
        raise ValueError(f"{url}: 参考表 第3表の見出しが想定と違う")
    parsed = []
    for number, row in enumerate(data, HEADER_ROWS + 1):
        if all(v is None for v in row):
            continue
        keys = [str(v) for v in row[:4]]
        if any("_" not in v for v in keys[1:]):
            raise ValueError(f"{url} {number} 行目: 地域・産業・経営組織のセルが想定と違う ({keys})")
        values = [_cell(v, f"{url} {number} 行目") for v in row[4:7]]
        parsed.append(dict(zip(COLUMNS, [*keys, *values, url], strict=True)))
    if not parsed:
        raise ValueError(f"{url}: 行が無い")
    return parsed


def fetch_local(app_id: str, spec: dict, cache_path) -> None:
    """load_local.py の fetch。Excel を取り、cache_path(表) の Parquet を書く。"""
    del app_id  # e-Stat の API は使わない
    (table,) = spec["tables"]
    out = cache_path(table)
    if out.exists():
        logger.info(f"  {table['name']}: 取得済み")
        return
    url = DOWNLOAD.format(table["stat_inf_id"])
    body = fetch(url, user_agent=USER_AGENT)
    if (found := hashlib.sha256(body).hexdigest()) != table["sha256"]:
        raise SystemExit(f"{url}: SHA-256 {found} が local_tables.yml と違う。差し替えの内容を確かめてから yml を直す")
    rows = pa.Table.from_pylist(parse(body, url), schema=SCHEMA)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".parquet.tmp")
    pq.write_table(rows, tmp)
    tmp.rename(out)
    logger.info(f"  {table['name']}: {rows.num_rows} 行")

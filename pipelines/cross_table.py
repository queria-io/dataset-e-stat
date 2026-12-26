"""1 回だけの調査の統計表を、e-Stat のファイルから「地域や男女などの見出し × 項目 × 値」の行にして取る。

load_local.py の fetcher。取るファイルと読み方は local_tables.yml の表ごとに書く。

Excel（統計表ファイル）:
    files        [{id: 統計表 ID, sha256: 中身の SHA-256, label: 行に付ける名前（省略可）}]
    header_rows  項目の見出しの行番号（1 始まり）。複数の段は | でつなぐ
    first_row    値の最初の行番号
    keys         {列名: 列番号（1 始まり）}
    items        取る項目の正規表現（省略すると全部）
    rows         {列名: 正規表現}。すべてに合う行だけを取る（省略すると全部）
    skip_dash    true なら「-」（該当数字なし）のセルを行にしない

統計GIS の小地域の CSV:
    gis_stats_id 統計表 ID（T001104 など）。47 都道府県分を取る

値と見出しは原典の文字のまま残し、数とコードに分けるのは dbt の stg で行う。
ファイルが差し替わると SHA-256 が合わずに止まる。
"""

import csv
import hashlib
import io
import itertools
import logging
import re
import zipfile
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

import openpyxl
import pyarrow as pa
import pyarrow.parquet as pq

from shared.fetch import fetch

logger = logging.getLogger("pipelines")

EXCEL_URL = "https://www.e-stat.go.jp/stat-search/file-download?statInfId={}&fileKind=0"
GIS_URL = "https://www.e-stat.go.jp/gis/statmap-search/data?statsId={}&code={:02}&downloadType=2"
USER_AGENT = "dataset-e-stat"
WORKERS = 4
# 数でないセル。- は該当数字なし、X は秘匿、... は集計していない
MARKS = {"-", "X", "...", "…"}
GIS_KEYS = {"KEY_CODE": "area_code", "CITYNAME": "city_name", "NAME": "area_name", "HTKSYORI": "secrecy_code", "HTKSAKI": "merged_into"}


def _cell(value, where: str) -> str:
    text = str(value).strip()
    if text in MARKS or re.fullmatch(r"-?\d+(\.\d+)?", text):
        return text
    raise ValueError(f"{where}: 数でも記号でもないセル {value!r}")


def _items(head: list[tuple], pattern: str) -> dict[int, str]:
    """{列の位置: 見出し}。段を | でつなぐ。"""
    names = {i: "|".join(str(c).strip() for c in cells) for i, cells in enumerate(zip(*head, strict=True)) if all(c is not None for c in cells)}
    return {i: name for i, name in names.items() if re.search(pattern, name)}


def parse_excel(body: bytes, table: dict, label: str | None, url: str) -> pa.Table:
    sheet = openpyxl.load_workbook(io.BytesIO(body), read_only=True).worksheets[0]
    rows = sheet.iter_rows(values_only=True)
    head = list(itertools.islice(rows, table["first_row"] - 1))
    keys = {name: column - 1 for name, column in table["keys"].items()}
    # 見出しの左に「項目名」と書く表があるので、見出しの列は最後のキーより右だけを見る
    items = {i: n for i, n in _items([head[r - 1] for r in table["header_rows"]], table.get("items", "")).items() if i > max(keys.values())}
    if not items:
        raise ValueError(f"{url}: 項目の見出しが想定と違う")
    columns = {name: [] for name in (*keys, "item", "value")}
    for number, row in enumerate(rows, table["first_row"]):
        if all(v is None for v in row):
            continue
        key = {name: None if row[i] is None else str(row[i]) for name, i in keys.items()}
        if not all(re.search(pattern, key[name] or "") for name, pattern in table.get("rows", {}).items()):
            continue
        for i, item in items.items():
            value = _cell(row[i], f"{url} {number} 行目")
            if table.get("skip_dash") and value == "-":
                continue
            for name, v in (*key.items(), ("item", item), ("value", value)):
                columns[name].append(v)
    return _table(columns, label, url)


def parse_gis(body: bytes, url: str) -> pa.Table:
    with zipfile.ZipFile(io.BytesIO(body)) as z:
        (name,) = z.namelist()
        header, titles, *rows = csv.reader(io.StringIO(z.read(name).decode("cp932")))
    keys = {out: header.index(column) for column, out in GIS_KEYS.items()}
    items = {i: titles[i] for i, column in enumerate(header) if re.fullmatch(r"T\d{9}", column)}
    columns = {name: [] for name in (*keys, "item", "value")}
    for number, row in enumerate(rows, 3):
        for i, item in items.items():
            for key, j in keys.items():
                columns[key].append(row[j] or None)
            columns["item"].append(item)
            columns["value"].append(_cell(row[i], f"{url} {number} 行目"))
    return _table(columns, None, url)


def _table(columns: dict[str, list], label: str | None, url: str) -> pa.Table:
    n = len(columns["value"])
    if not n:
        raise ValueError(f"{url}: 行が無い")
    if label:
        columns = {**columns, "label": [label] * n}
    return pa.table({**columns, "source_url": [url] * n}, schema=pa.schema([(c, pa.string()) for c in (*columns, "source_url")]))


def _download(file: dict, folder: Path) -> bytes:
    """ファイルを取る。取れたものは folder に残し、途中で止まっても次の回は残りだけを取る。"""
    path = folder / f"{file['id']}.xlsx"
    if path.exists() and hashlib.sha256(body := path.read_bytes()).hexdigest() == file["sha256"]:
        return body
    url = EXCEL_URL.format(file["id"])
    body = fetch(url, user_agent=USER_AGENT)
    if (found := hashlib.sha256(body).hexdigest()) != file["sha256"]:
        raise RuntimeError(f"{url}: SHA-256 {found} が local_tables.yml と違う。差し替えの内容を確かめてから yml を直す")
    folder.mkdir(parents=True, exist_ok=True)
    path.write_bytes(body)
    return body


def _excel(table: dict, folder: Path) -> list[pa.Table]:
    # 取得はスレッド、パースはプロセスで並べる。取得の例外 (HTTPError) はプロセスをまたいで渡せない
    files = table["files"]
    with ThreadPoolExecutor(WORKERS) as pool:
        bodies = list(pool.map(_download, files, itertools.repeat(folder)))
    with ProcessPoolExecutor(WORKERS) as pool:
        return list(
            pool.map(
                parse_excel,
                bodies,
                itertools.repeat(table),
                [f.get("label") for f in files],
                [EXCEL_URL.format(f["id"]) for f in files],
            )
        )


def _gis(stats_id: str, prefecture: int) -> pa.Table:
    url = GIS_URL.format(stats_id, prefecture)
    return parse_gis(fetch(url, user_agent=USER_AGENT), url)


def fetch_local(app_id: str | None, spec: dict, cache_path) -> None:
    """load_local.py の fetch。表ごとの Parquet を cache_path(表) に書く。"""
    del app_id  # e-Stat の API は使わない
    for table in spec["tables"]:
        out = cache_path(table)
        if out.exists():
            logger.info(f"  {table['name']}: 取得済み")
            continue
        if "gis_stats_id" in table:
            with ThreadPoolExecutor(WORKERS) as pool:
                parts = list(pool.map(lambda p: _gis(table["gis_stats_id"], p), range(1, 48)))
        else:
            parts = _excel(table, out.parent)
        rows = pa.concat_tables(parts)
        out.parent.mkdir(parents=True, exist_ok=True)
        tmp = out.with_suffix(".parquet.tmp")
        pq.write_table(rows, tmp)
        tmp.rename(out)
        logger.info(f"  {table['name']}: {rows.num_rows} 行")

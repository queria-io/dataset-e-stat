"""統計表ファイル (Excel・CSV) の取得の記録 (source_files)。

ファイルで配られる統計を取るパイプラインは、取得したファイルの一覧を主題ごとの
source_files テーブルにし、raw の各行に元のファイルの sha256 (source_sha256) を持たせる。
1 行が 1 つのファイルで、同じ URL でも中身が変われば別の行にする。前のバージョンの
一覧に、今回取得して中身が変わったファイルの行を足していく。

ファイル本体は保存しない。e-Stat の統計表ファイルは URL から取得し直せる。
列の形は dataset-shared の README「元のファイル」。
"""

import logging
import os
import time
from contextlib import contextmanager
from pathlib import Path
from urllib.error import HTTPError

import pyarrow as pa
import pyarrow.parquet as pq

from shared.fetch import fetch_file

logger = logging.getLogger("pipelines")

USER_AGENT = "dataset-e-stat"
# 統計表ファイルの配信は、存在する URL にも 404 を返す窓を持つ
_NOT_FOUND_RETRIES = 5

SCHEMA = pa.schema(
    [
        ("url", pa.string()),
        ("page_url", pa.string()),
        ("sha256", pa.string()),
        ("bytes", pa.int64()),
        ("media_type", pa.string()),
        # fetch_file が返す ISO 8601 の文字列のまま持ち、stg で TIMESTAMPTZ にする
        ("retrieved_at", pa.string()),
        ("etag", pa.string()),
        ("last_modified", pa.string()),
    ]
)


def attach_working_catalog(con) -> None:
    """fdl checkout した作業中の DuckLake を読み取り専用で開く。"""
    con.execute("INSTALL ducklake; LOAD ducklake; INSTALL sqlite; LOAD sqlite; INSTALL httpfs; LOAD httpfs")
    working = os.environ["FDL_WORKING"].replace("'", "''")
    # profiles.yml と同じく、この実行で書いたデータファイルは FDL_DATA_PATH から読む
    data_path = os.environ.get("FDL_DATA_PATH", "").replace("'", "''")
    options = f", DATA_PATH '{data_path}', OVERRIDE_DATA_PATH true" if data_path else ""
    con.execute(f"ATTACH 'ducklake:sqlite:{working}' AS previous (READ_ONLY{options})")


@contextmanager
def previous_catalog():
    """fdl clone が用意した前回のカタログを読み取り専用で開く。"""
    working = os.environ.get("FDL_WORKING")
    if not working:
        yield None
        return
    import duckdb

    con = duckdb.connect()
    try:
        attach_working_catalog(con)
        con.execute("SET TimeZone = 'UTC'")
        yield con
    finally:
        con.close()


def previous_rows(schema: str) -> list[dict]:
    """前のバージョンの <schema>.source_files。fdl checkout した作業中のカタログから読む。

    移行用: 改名前のバージョンは <schema>.source_file (url 列) なので、source_files が無いときはそちらから読む。
    公開中のバージョンがすべて source_files になった後の最初の変更で、この分岐を消す。
    """
    with previous_catalog() as con:
        if con is None:
            logger.info("  %s: FDL_WORKING が無いので、前のバージョンのファイル一覧は引き継がない", schema)
        return read_previous_rows(con, schema)


def previous_table_exists(con, schema: str, table: str) -> bool:
    return con is not None and bool(
        con.execute(
            "SELECT count(*) FROM information_schema.tables "
            "WHERE table_catalog = 'previous' AND table_schema = ? AND table_name = ?",
            [schema, table],
        ).fetchone()[0]
    )


def read_previous_rows(con, schema: str) -> list[dict]:
    tables = {
        name: url_column
        for name, url_column in (("source_files", "source_url"), ("source_file", "url"))
        if previous_table_exists(con, schema, name)
    }
    if not tables:
        return []
    table, url_column = next(iter(tables.items()))
    columns = ", ".join(
        "strftime(retrieved_at, '%Y-%m-%dT%H:%M:%S+00:00') AS retrieved_at"
        if c == "retrieved_at"
        else f"{url_column} AS url"
        if c == "url"
        else c
        for c in SCHEMA.names
    )
    return con.execute(f"SELECT {columns} FROM previous.{schema}.{table}").fetch_arrow_table().to_pylist()


def fetch(url: str, path: Path, previous: list[dict], page_url: str | None = None) -> dict:
    """url を path に取得し、source_files の 1 行を返す。"""
    last = max((r for r in previous if r["url"] == url), key=lambda r: r["retrieved_at"], default=None)
    for attempt in range(_NOT_FOUND_RETRIES):
        try:
            row = fetch_file(url, path, previous=last, user_agent=USER_AGENT, timeout=300)
            break
        except HTTPError as e:
            if e.code != 404 or attempt == _NOT_FOUND_RETRIES - 1:
                raise
            logger.warning(f"  404, retry in {2**attempt}s: {url}")
            time.sleep(2**attempt)
    return {**row, "page_url": page_url}


def write(path: Path, fetched: list[dict], previous: list[dict]) -> None:
    """前のバージョンの一覧に、今回の取得で初めて見た (url, sha256) の行を足して書く。"""
    rows = {(r["url"], r["sha256"]): r for r in previous}
    for r in fetched:
        rows.setdefault((r["url"], r["sha256"]), r)
    pq.write_table(pa.Table.from_pylist([{n: r.get(n) for n in SCHEMA.names} for r in rows.values()], schema=SCHEMA), path)

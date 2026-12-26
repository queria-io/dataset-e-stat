"""平成27年国勢調査の町丁・字等の境界 (統計GIS の GML、47 都道府県) を取る。

load_local.py の fetcher (local_tables.yml の census_boundary_2015)。もう変わらない境界なので、
CI の Sync では取らない。1 行が GML の図形 1 件で、属性は原典の値のまま、図形は WKB で持つ。
"""

import logging
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import Request
from zipfile import ZipFile

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq

from pipelines.gis_download import download_with_retry

logger = logging.getLogger("pipelines")

URL = (
    "https://www.e-stat.go.jp/gis/statmap-search/data"
    "?dlserveyId=A002005212015&code={:02}&coordSys=1&format=gml&downloadType=5&datum=2011"
)
WORKERS = 4
COLUMNS = {
    "KEY_CODE": "key_code",
    "PREF": "prefecture_code",
    "PREF_NAME": "prefecture",
    "CITY": "city_code",
    "CITY_NAME": "city_and_county",
    "S_NAME": "area_name",
    "HCODE": "hcode",
    "KIGO_E": "duplicate_symbol",
    "KIGO_D": "enclave_symbol",
    "KIGO_I": "island_symbol",
    "JINKO": "population",
    "SETAI": "households",
}
INTEGERS = {"HCODE": "INTEGER", "JINKO": "INTEGER", "SETAI": "INTEGER"}


def _download(folder: Path, prefecture: int) -> Path:
    """GML を folder に置く。取得済みなら使い回す。"""
    path = folder / f"h27ka{prefecture:02}.gml"
    if not path.exists():
        archive = path.with_suffix(".zip")
        download_with_retry(Request(URL.format(prefecture), headers={"User-Agent": "dataset-e-stat"}), archive)
        with ZipFile(archive) as z:
            partial = path.with_suffix(".tmp")
            partial.write_bytes(z.read(path.name))
        partial.rename(path)
        archive.unlink()
    return path


def parse(path: Path) -> pa.Table:
    """GML の図形を行にする。その県に値が 1 つも無い属性は GML の列に無いので NULL にする。"""
    # 指定しないと 01 が整数の 1 になり、コードの先頭の 0 が消える。型の推定の結果は .gfs に残るので消してから読む
    os.environ["GML_FIELDTYPES"] = "ALWAYS_STRING"
    path.with_suffix(".gfs").unlink(missing_ok=True)
    with duckdb.connect() as con:
        con.execute("INSTALL spatial; LOAD spatial")
        types = {name: kind for name, kind, *_ in con.execute("DESCRIBE FROM ST_Read(?)", [str(path)]).fetchall()}
        # 図形の列の名前は DuckDB のバージョンで違う
        [geometry] = [name for name, kind in types.items() if kind.startswith("GEOMETRY")]
        if missing := {"KEY_CODE", "PREF", "CITY", "HCODE", "JINKO"} - types.keys():
            raise RuntimeError(f"{path.name}: 列が無い {sorted(missing)}")
        columns = ", ".join(
            f"{source if source in types else 'NULL'}::{INTEGERS.get(source, 'VARCHAR')} AS {name}" for source, name in COLUMNS.items()
        )
        return con.execute(
            f'SELECT {columns}, ST_AsWKB("{geometry}")::BLOB AS geometry_wkb FROM ST_Read(?) WHERE "{geometry}" IS NOT NULL', [str(path)]
        ).to_arrow_table()


def fetch_local(app_id: str | None, spec: dict, cache_path) -> None:
    """load_local.py の fetch。表の Parquet を cache_path(表) に書く。"""
    del app_id  # e-Stat の API は使わない
    [table] = spec["tables"]
    out = cache_path(table)
    if out.exists():
        logger.info(f"  {table['name']}: 取得済み")
        return
    out.parent.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(WORKERS) as pool:
        paths = list(pool.map(lambda p: _download(out.parent, p), range(1, 48)))
    rows = pa.concat_tables([parse(p) for p in paths])
    tmp = out.with_suffix(".parquet.tmp")
    pq.write_table(rows, tmp)
    tmp.rename(out)
    logger.info(f"  {table['name']}: {rows.num_rows} 行")

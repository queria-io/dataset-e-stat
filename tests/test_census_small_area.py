import contextlib

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq

from pipelines import census_small_area as small_area

SPEC = {"name": "census_small_area_age", "title_prefix": "年齢"}
TABLE = "e_stat._source.census_small_area_age"


def run(monkeypatch, tmp_path, con, versions, **options):
    """統計表 → 更新日 の一覧で 1 回取り込み、取得した統計表を返す。取得は同時に進むので並べ替える。"""
    fetched = []

    def fetch_table(app_id, stats_data_id, out):
        fetched.append(stats_data_id)
        rows = {"area": [f"{stats_data_id}-{versions[stats_data_id]}"], "value": [1.0]}
        pq.write_table(pa.table(rows), out / "0.parquet")

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(small_area, "SMALL_AREA_TABLES", [SPEC])
    monkeypatch.setattr(small_area, "working_catalog", lambda _: contextlib.nullcontext(con))
    monkeypatch.setattr(small_area, "fetch_small_area_ids", lambda *_: versions)
    monkeypatch.setattr(small_area, "fetch_table", fetch_table)
    small_area.load_small_area("app-id", **options)
    return sorted(fetched)


def areas(con):
    return [area for (area,) in con.execute(f"SELECT area FROM {TABLE} ORDER BY area").fetchall()]


def catalog():
    con = duckdb.connect()
    con.execute("ATTACH ':memory:' AS e_stat; CREATE SCHEMA e_stat._source")
    return con


def test_only_updated_tables_are_fetched(monkeypatch, tmp_path):
    con = catalog()
    assert run(monkeypatch, tmp_path, con, {"01": "2022-01-01", "02": "2022-01-01"}) == ["01", "02"]
    assert run(monkeypatch, tmp_path, con, {"01": "2022-01-01", "02": "2023-01-01"}) == ["02"]
    assert areas(con) == ["01-2022-01-01", "02-2023-01-01"]
    assert run(monkeypatch, tmp_path, con, {"01": "2022-01-01", "02": "2023-01-01"}, refresh=True) == ["01", "02"]
    assert areas(con) == ["01-2022-01-01", "02-2023-01-01"]


def test_table_without_unit_is_rebuilt(monkeypatch, tmp_path):
    con = catalog()
    con.execute(f"CREATE TABLE {TABLE} AS SELECT 'old' AS area, 1.0 AS value")
    con.execute("CREATE TABLE e_stat._source.mesh_population AS SELECT 'mesh' AS area")
    run(monkeypatch, tmp_path, con, {"01": "2022-01-01"})
    assert areas(con) == ["01-2022-01-01"]
    assert con.execute("SELECT count(*) FROM e_stat._source.mesh_population").fetchone() == (1,)

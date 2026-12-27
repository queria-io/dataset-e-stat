from pathlib import Path
from types import SimpleNamespace

import dlt
import pytest
import yaml
from dlt.pipeline.exceptions import PipelineStepFailed
from estat_api_dlt_helper import estat_source, estat_table
from estat_api_dlt_helper.api.client import EstatApiClient

from pipelines import ssds


def response(sid, updated, rows, start):
    code = {"@code": "1", "$": "試験"}
    info = {
        "@id": sid,
        "STAT_NAME": code,
        "GOV_ORG": code,
        "STATISTICS_NAME": "試験",
        "TITLE": "試験",
        "CYCLE": "年",
        "SURVEY_DATE": "2023",
        "OPEN_DATE": updated,
        "SMALL_AREA": "0",
        "COLLECT_AREA": "全国",
        "MAIN_CATEGORY": code,
        "SUB_CATEGORY": code,
        "OVERALL_TOTAL_NUMBER": len(rows),
        "UPDATED_DATE": updated,
        "STATISTICS_NAME_SPEC": {"TABULATION_CATEGORY": "試験"},
        "DESCRIPTION": "",
        "TITLE_SPEC": {"TABLE_NAME": "試験"},
    }
    page = rows[start - 1 : start + 1]
    return {
        "GET_STATS_DATA": {
            "RESULT": {"STATUS": 0},
            "STATISTICAL_DATA": {
                "TABLE_INF": info,
                "CLASS_INF": {
                    "CLASS_OBJ": [
                        {
                            "@id": "cat01",
                            "@name": "指標",
                            "CLASS": [
                                {"@code": item, "@name": f"指標{item}"}
                                for item in sorted({r[1] for r in rows})
                            ],
                        }
                    ]
                },
                "RESULT_INF": {
                    "FROM_NUMBER": start,
                    "TO_NUMBER": start + len(page) - 1,
                    "TOTAL_NUMBER": len(rows),
                },
                "DATA_INF": {
                    "VALUE": [
                        {"@time": year, "@cat01": item, "$": str(value)}
                        for year, item, value in page
                    ]
                },
            },
        }
    }


@pytest.fixture
def sync(tmp_path, monkeypatch):
    pipeline = dlt.pipeline(
        pipeline_name="estat",
        pipelines_dir=str(tmp_path / "pipelines"),
        destination=dlt.destinations.duckdb(str(tmp_path / "test.duckdb")),
        dataset_name="_source",
    )
    api = SimpleNamespace(
        date="2026-01-01",
        calls=[],
        fail=False,
        rows=[("2022", "A", 1), ("2022", "B", 2), ("2023", "A", 3)],
    )
    table = {
        "statsDataId": "0000020204",
        "name": "city_administration",
        "incremental": True,
        "merge_keys": ["time", "cat01"],
        "api_params": {"cdArea": "00000"},
        "initial_time": "2022",
    }

    def get(self, stats_data_id, start_position, limit, **params):
        api.calls.append((stats_data_id, start_position, params))
        if api.fail and start_position > 1:
            raise RuntimeError("page failed")
        rows = [r for r in api.rows if r[0] >= params.get("cdTimeFrom", "")]
        return response(stats_data_id, api.date, rows, start_position)

    monkeypatch.setattr(ssds, "PAGE_SIZE", 2)
    monkeypatch.setattr(EstatApiClient, "get_stats_data", get)

    def run(restart=False):
        nonlocal pipeline
        if restart:
            pipeline = dlt.pipeline(
                pipeline_name="estat",
                pipelines_dir=str(tmp_path / "fresh"),
                destination=pipeline.destination,
                dataset_name="_source",
            )
            api.pipeline = pipeline
        api.calls.clear()
        pipeline.run(
            dlt.resource(
                [
                    {
                        "@id": t["statsDataId"],
                        "UPDATED_DATE": api.date,
                        "OVERALL_TOTAL_NUMBER": len(api.rows),
                    }
                    for t in api.tables
                ],
                name="stats_list",
                write_disposition="replace",
            )
        )
        ssds.load_tables(pipeline, "dummy", {"tables": api.tables})

    def read(name="city_administration"):
        with pipeline.sql_client() as client:
            return client.execute_sql(
                f"SELECT time, cat01, value FROM _source.{name} ORDER BY 1, 2"
            )

    api.tables = [table]
    api.run, api.read, api.pipeline = run, read, pipeline
    return api


def test_first_load_and_unchanged(sync):
    sync.run()
    assert sync.read() == sync.rows
    assert [start for _, start, _ in sync.calls] == [1, 3]
    for _, _, params in sync.calls:
        assert params["cdArea"] == "00000"
        assert params["cdTimeFrom"] == "2022"
    sync.run()
    assert not sync.calls
    assert sync.read() == sync.rows


def test_late_and_corrected(sync):
    sync.run()
    sync.date = "2026-02-01"
    sync.rows[0] = ("2022", "A", 10)
    sync.rows.insert(2, ("2022", "C", 4))
    sync.run()
    assert sync.read() == sync.rows


def test_removed_key(sync):
    sync.run()
    sync.date = "2026-02-01"
    sync.rows.pop(1)
    sync.run()
    assert sync.read() == sync.rows


def test_failed_page_and_retry(sync):
    sync.run()
    previous = sync.read()
    sync.date = "2026-02-01"
    sync.rows.extend([("2023", "B", 4), ("2023", "C", 5)])
    sync.fail = True
    with pytest.raises(PipelineStepFailed, match="page failed"):
        sync.run()
    assert sync.read() == previous
    assert (
        dlt.current.source_state("estat")["loaded_tables"]["city_administration"]["updated_date"]
        == "2026-01-01"
    )
    sync.fail = False
    sync.run()
    assert sync.read() == sync.rows
    sync.run()
    assert not sync.calls


def test_resume_and_keep_previous_until_complete(sync, monkeypatch):
    sync.run()
    previous = sync.read()
    monkeypatch.setattr(ssds, "MAX_REQUESTS", 1)
    sync.date = "2026-02-01"
    sync.rows = [("2022", str(i), i) for i in range(5)]
    for start in (1, 3):
        sync.run()
        assert [call[1] for call in sync.calls] == [start]
        assert sync.read() == previous
    sync.run(restart=True)
    assert [call[1] for call in sync.calls] == [5]
    assert sync.read() == sync.rows
    assert sync.read("pending_city_administration") == []
    with sync.pipeline.sql_client() as sql:
        assert sql.execute_sql(
            "SELECT cat01_metadata->>'$.name' FROM _source.city_administration ORDER BY cat01"
        ) == [(f"指標{i}",) for i in range(5)]
    sync.run()
    assert not sync.calls


def test_restart_pending_on_revision(sync, monkeypatch):
    sync.run()
    monkeypatch.setattr(ssds, "MAX_REQUESTS", 1)
    sync.date = "2026-02-01"
    sync.run()
    sync.date = "2026-03-01"
    sync.rows[0] = ("2022", "A", 20)
    sync.run()
    assert [call[1] for call in sync.calls] == [1]
    sync.run()
    assert sync.read() == sync.rows


def test_shared_id_and_budget(sync, monkeypatch):
    sync.tables.append(dict(sync.tables[0], name="second_table"))
    sync.run()
    monkeypatch.setattr(ssds, "MAX_REQUESTS", 2)
    sync.date = "2026-02-01"
    sync.rows.pop(1)
    sync.rows.append(("2023", "B", 10))
    sync.run()
    assert sync.read() == sync.rows
    assert sync.read("second_table") != sync.rows
    sync.run()
    assert sync.read("second_table") == sync.rows
    sync.run()
    assert not sync.calls


def test_group_switches_together(sync, monkeypatch):
    sync.tables[0]["refresh_group"] = "paired"
    sync.tables.append(dict(sync.tables[0], name="second_table"))
    sync.run()
    previous = sync.read()
    monkeypatch.setattr(ssds, "MAX_REQUESTS", 3)
    sync.date = "2026-02-01"
    sync.rows[0] = ("2022", "A", 21)
    sync.run()
    assert sync.read() == sync.read("second_table") == previous
    sync.run()
    assert [call[1] for call in sync.calls] == [3]
    assert sync.read() == sync.read("second_table") == sync.rows


def test_legacy_cursor_does_not_limit_first_refresh(sync):
    table = sync.tables[0]
    del table["api_params"], table["initial_time"]
    legacy = estat_table(
        stats_data_id=table["statsDataId"],
        table_name=table["name"],
        app_id="dummy",
        write_disposition="merge",
        primary_key=["time", "cat01"],
        incremental=dlt.sources.incremental("time", initial_value="0000000000", primary_key=()),
    )
    sync.pipeline.run(estat_source(app_id="dummy", tables=[legacy.add_map(ssds.drop_stat_inf)]))
    sync.rows.pop(0)
    sync.rows.insert(0, ("2021", "B", 8))
    sync.run(restart=True)
    assert "cdTimeFrom" not in sync.calls[0][2]
    assert sync.read() == sync.rows


@pytest.mark.parametrize("problem", ["date", "status", "truncated", "total", "start"])
def test_invalid_second_page_keeps_previous(sync, monkeypatch, problem):
    sync.run()
    previous = sync.read()
    sync.date = "2026-02-01"
    sync.rows[0] = ("2022", "A", 10)
    original = EstatApiClient.get_stats_data

    def invalid(client, stats_data_id, **kwargs):
        page = original(client, stats_data_id, **kwargs)
        if kwargs["start_position"] > 1:
            result = page["GET_STATS_DATA"]
            data = result["STATISTICAL_DATA"]
            if problem == "date":
                data["TABLE_INF"]["UPDATED_DATE"] = "2026-02-02"
            elif problem == "status":
                result["RESULT"]["STATUS"] = 2
            elif problem == "truncated":
                data["DATA_INF"]["VALUE"].clear()
            elif problem == "total":
                data["RESULT_INF"]["TOTAL_NUMBER"] += 1
            else:
                data["RESULT_INF"]["FROM_NUMBER"] = 1
        return page

    monkeypatch.setattr(EstatApiClient, "get_stats_data", invalid)
    if problem == "total":
        sync.run()
    else:
        with pytest.raises(PipelineStepFailed):
            sync.run()
    assert sync.read() == previous
    monkeypatch.setattr(EstatApiClient, "get_stats_data", original)
    sync.run()
    assert sync.read() == sync.rows


def test_missing_member_exempts_entire_group(sync, monkeypatch):
    sync.tables[0]["refresh_group"] = "paired"
    sync.tables.append(dict(sync.tables[0], name="existing", refresh_group="other"))
    sync.run()
    sync.date = "2026-02-01"
    sync.rows[0] = ("2022", "A", 25)
    sync.tables.append(dict(sync.tables[0], name="new_member"))
    monkeypatch.setattr(ssds, "MAX_REQUESTS", 2)
    sync.run()
    assert sync.read() == sync.read("new_member") == sync.rows
    assert sync.read("existing") == sync.rows
    assert len(sync.calls) == 6


@pytest.mark.parametrize("new_size", [1, 5])
def test_total_changed_on_resume(sync, monkeypatch, new_size):
    sync.run()
    sync.date = "2026-02-01"
    monkeypatch.setattr(ssds, "MAX_REQUESTS", 1)
    sync.run()
    sync.rows = [("2022", str(i), i) for i in range(new_size)]
    monkeypatch.setattr(ssds, "MAX_REQUESTS", 4)
    sync.run()
    assert [call[1] for call in sync.calls][:2] == [3, 1]
    assert sync.read() == sync.rows
    sync.run(restart=True)
    assert not sync.calls


def test_total_changed_inside_resumed_batch(sync, monkeypatch):
    sync.run()
    previous = sync.read()
    sync.date = "2026-02-01"
    sync.rows = [("2022", str(i), i) for i in range(6)]
    monkeypatch.setattr(ssds, "MAX_REQUESTS", 1)
    sync.run()
    monkeypatch.setattr(ssds, "MAX_REQUESTS", 4)
    original = EstatApiClient.get_stats_data

    def changed(client, sid, **kwargs):
        if kwargs["start_position"] == 5:
            sync.rows[0] = ("2022", "0", 99)
            sync.rows.insert(1, ("2022", "00", 1))
        return original(client, sid, **kwargs)

    monkeypatch.setattr(EstatApiClient, "get_stats_data", changed)
    sync.run()
    assert sync.read() == previous
    assert sync.read("pending_city_administration") == []
    monkeypatch.setattr(EstatApiClient, "get_stats_data", original)
    sync.run(restart=True)
    assert sync.calls[0][1] == 1
    assert sync.read() == sync.rows


@pytest.mark.parametrize("year,size", [(2006, 3), (2016, 3), (2021, 4)])
def test_time_use_group_by_survey_year(year, size):
    tables = yaml.safe_load((Path(ssds.__file__).parents[1] / "tables.yml").read_text())["tables"]
    names = {
        t["name"]
        for t in tables
        if t["name"].startswith("time_use_") and t["name"].endswith(str(year))
    }
    assert len(names) == size
    grouped = {t["name"] for t in tables if t.get("refresh_group") == f"time_use_{year}"}
    assert grouped == names


def test_total_changed_on_last_allowed_request(sync, monkeypatch):
    sync.run()
    previous = sync.read()
    sync.date = "2026-02-01"
    monkeypatch.setattr(ssds, "MAX_REQUESTS", 1)
    sync.run()
    sync.rows = [("2022", "X", 42)]
    sync.run()
    assert [call[1] for call in sync.calls] == [3]
    assert sync.read() == previous
    assert sync.read("pending_city_administration") == []
    sync.run(restart=True)
    assert [call[1] for call in sync.calls] == [1]
    assert sync.read() == sync.rows


def test_new_table_retries_total_change_in_same_sync(sync, monkeypatch):
    original = EstatApiClient.get_stats_data

    def changed(client, sid, **kwargs):
        if kwargs["start_position"] == 3 and len(sync.rows) == 3:
            sync.rows[0] = ("2022", "A", 42)
            sync.rows.append(("2023", "B", 4))
        return original(client, sid, **kwargs)

    monkeypatch.setattr(EstatApiClient, "get_stats_data", changed)
    sync.run()
    assert [call[1] for call in sync.calls] == [1, 3, 1, 3]
    assert sync.read() == sync.rows


def test_shifted_page_with_same_date_and_total(sync, monkeypatch):
    sync.run()
    previous = sync.read()
    sync.date = "2026-02-01"
    monkeypatch.setattr(ssds, "MAX_REQUESTS", 1)
    sync.run()
    # 先頭に1行増え、末尾の1行が消えた。取得済みの B が次のページにも現れる。
    sync.rows = [("2022", "0", 9), ("2022", "A", 1), ("2022", "B", 20)]
    sync.run()
    assert sync.read() == previous
    assert sync.read("pending_city_administration") == []
    sync.run(restart=True)
    assert [call[1] for call in sync.calls] == [1]
    sync.run()
    assert sync.read() == sync.rows


@pytest.mark.parametrize("existing", [True, False])
def test_shifted_page_inside_one_sync(sync, monkeypatch, existing):
    if existing:
        sync.run()
    previous = sync.read() if existing else None
    sync.date = "2026-02-01"
    original = EstatApiClient.get_stats_data

    def shifted(client, sid, **kwargs):
        if kwargs["start_position"] == 3:
            sync.rows = [("2022", "0", 9), ("2022", "A", 1), ("2022", "B", 20)]
        return original(client, sid, **kwargs)

    monkeypatch.setattr(EstatApiClient, "get_stats_data", shifted)
    sync.run()
    if existing:
        assert sync.read() == previous
        sync.run()
    assert sync.read() == sync.rows


def test_duplicate_key_keeps_previous_and_continues(sync):
    other = sync.tables[0] | {"statsDataId": "0000020205", "name": "city_culture"}
    sync.tables.append(other)
    sync.run()
    previous = sync.read()
    original = EstatApiClient.get_stats_data
    sync.date = "2026-02-01"
    revised = [("2022", "A", 10)]

    def duplicated(client, sid, **kwargs):
        sync.rows = revised * 2 if sid == "0000020204" else revised
        return original(client, sid, **kwargs)

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(EstatApiClient, "get_stats_data", duplicated)
        sync.run()
    assert sync.read() == previous
    assert sync.read("city_culture") == revised


def test_duplicate_check_after_interrupted_sync(sync, monkeypatch):
    sync.run()
    previous = sync.read()
    sync.date = "2026-02-01"
    sync.rows = [("2022", "A", 10)] * 2

    # 最終ページを保存した後、置き換える前に止まる。
    def interrupted(*args):
        raise KeyboardInterrupt

    with monkeypatch.context() as patch:
        patch.setattr(ssds, "_has_duplicates", interrupted)
        with pytest.raises(KeyboardInterrupt):
            sync.run()
    sync.run(restart=True)
    assert not sync.calls
    assert sync.read() == previous
    assert sync.read("pending_city_administration") == []

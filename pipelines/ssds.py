"""tables.yml の統計表の取得 (getStatsData)。"""

import logging

import dlt
import pyarrow as pa
from dlt.pipeline.exceptions import PipelineStepFailed
from estat_api_dlt_helper import estat_source, estat_table
from estat_api_dlt_helper.api.client import EstatApiClient
from estat_api_dlt_helper.parser.response_parser import parse_response
from requests import RequestException

from pipelines.service_industry_sales import RESOURCE_NAME, sales_resource


def drop_stat_inf(table: pa.Table) -> pa.Table:
    """行ごとに複製される stat_inf (統計表メタ) 列を落とす。

    estat_api_dlt_helper は全行に同一の TABLE_INF struct (統計表名・調査日等、
    約670バイト/行で 1 行の約8割) を複製して載せる。この情報は別リソース由来の
    catalog.statistics_tables / main.stg_stats_list に統計表単位で完全に含まれており、
    stg / mart からは一切参照されない冗長な列。ロード時の DuckDB メモリを支配し
    巨大テーブルでは OOM の原因になるため、SSDS と census 系の全テーブルで除去する。
    """
    if "stat_inf" in table.column_names:
        return table.drop_columns(["stat_inf"])
    return table


# 10万行あたり21秒なら70回で約25分。残りは次の Sync で取得する。
PAGE_SIZE = 100_000
MAX_REQUESTS = 70
logger = logging.getLogger(__name__)


class _TotalChanged(Exception):
    """総件数の変化やキーの重複により、保存済みの位置を使えない。"""


def _page(client, version, start, total=None):
    sid = version["id"]
    try:
        response = client.get_stats_data(
            sid, start_position=start, limit=PAGE_SIZE, **version["params"]
        )
    except RequestException as error:
        raise RuntimeError(f"{sid}: 取得に失敗しました ({type(error).__name__})") from None

    result = response["GET_STATS_DATA"]
    status = result["RESULT"]["STATUS"]
    if status == 1 and total is not None:
        # 行数が減り、再開位置に該当する行がなくなった場合。
        raise _TotalChanged(f"{sid}: {start} 行目がありません")
    if status != 0:
        raise ValueError(f"{sid}: e-Stat API ステータス {status}")
    data = result["STATISTICAL_DATA"]
    info = data["TABLE_INF"]
    if info["@id"] != sid or info["UPDATED_DATE"] != version["updated_date"]:
        raise ValueError(f"{sid}: 統計表一覧と取得した表の ID または更新日が異なります")
    bounds = data["RESULT_INF"]
    count = int(bounds["TOTAL_NUMBER"])
    if total is not None and count != total:
        raise _TotalChanged(f"{sid}: 総件数が {total} から {count} に変わりました")
    if count < start:
        raise ValueError(f"{sid}: 総件数が不正です ({count})")
    end = min(start + PAGE_SIZE - 1, count)
    batch = drop_stat_inf(parse_response(response))
    if (int(bounds["FROM_NUMBER"]), int(bounds["TO_NUMBER"]), len(batch)) != (
        start,
        end,
        end - start + 1,
    ):
        raise ValueError(f"{sid}: {start}〜{end} 行目の取得に失敗しました")
    return batch, count


def _pending_rows(pipeline, table, expected):
    with pipeline.sql_client() as sql:
        name = sql.make_qualified_table_name(table)
        seen = 0
        with sql.execute_query(f"SELECT * FROM {name}") as cursor:
            for batch in cursor.iter_arrow(PAGE_SIZE):
                seen += len(batch)
                yield batch.drop_columns([c for c in batch.column_names if c.startswith("_dlt_")])
        if seen != expected:
            raise ValueError(f"{table}: 保存した行数が一致しません ({seen} / {expected})")


def _resource(name, version, rows, progress=None, append=False, metadata=()):
    @dlt.resource(
        name=f"pending_{name}" if progress else name,
        write_disposition="append" if append else "replace",
        # 従来の merge で主キー列に付いた NOT NULL を維持する。
        primary_key=version["keys"],
        columns={c: {"data_type": "json"} for c in metadata},
        schema_contract={"tables": "evolve", "columns": "evolve", "data_type": "freeze"},
    )
    def snapshot():
        yield from rows
        # データと同じロードに状態を含める。途中のページは取得済みの更新日と区別する。
        source = dlt.current.source_state()
        pending = source.setdefault("pending", {})
        if progress:
            pending[name] = dict(version=version, **progress)
        else:
            source.setdefault("loaded_tables", {})[name] = version
            pending.pop(name, None)

    return snapshot


def _pages(client, version, first, offset, stop, total):
    yield first
    for start in range(offset + PAGE_SIZE + 1, stop + 1, PAGE_SIZE):
        batch, _ = _page(client, version, start, total)
        yield batch


def _discard_pending(pipeline, client, name):
    # 空の replace と再開位置の削除を同じロードで保存する。
    @dlt.resource(name=f"pending_{name}", write_disposition="replace")
    def discard():
        dlt.current.source_state()["pending"].pop(name)
        yield dlt.mark.materialize_table_schema()

    pipeline.run(estat_source(app_id=client.app_id, tables=[discard])).raise_on_failed_jobs()


def _load_group(pipeline, client, group, budget):
    """相互に照合する表は、変更された表がすべてそろうまで前回分を使う。"""
    pending = dlt.current.source_state("estat").get("pending", {})
    ready = []
    for name, version in group.items():
        # 途中で更新日や絞り込み条件が変わったら先頭から取る。
        previous = pending.get(name, {})
        resume = previous.get("version") == version
        offset = previous["offset"] if resume else 0
        total = previous["total"] if resume else None
        if offset == total:
            metadata = previous["metadata"]
        else:
            if budget == 0:
                return 0
            try:
                first, total = _page(client, version, offset + 1, total)
            except _TotalChanged as error:
                logger.info("%s。先頭から取得します", error)
                _discard_pending(pipeline, client, name)
                if budget is not None:
                    budget -= 1
                    if not budget:
                        return 0
                offset, resume = 0, False
                first, total = _page(client, version, 1)
            stop = total
            if budget is not None:
                stop = min(offset + budget * PAGE_SIZE, total)
                budget -= (stop - offset + PAGE_SIZE - 1) // PAGE_SIZE
            metadata = [c for c in first.column_names if c.endswith("_metadata")]
            rows = _pages(client, version, first, offset, stop, total)
            # DuckDB から読み戻すメタデータは JSON 文字列、API は Arrow struct。
            # 両方を混ぜず、複数ページの表は最終ページも保存し、キーの重複を調べてから読み戻す。
            progress = None
            if previous or total > PAGE_SIZE or len(group) > 1:
                progress = {"offset": stop, "total": total, "metadata": metadata}
            resource = _resource(name, version, rows, progress, append=resume, metadata=metadata)
            try:
                pipeline.run(
                    estat_source(app_id=client.app_id, tables=[resource])
                ).raise_on_failed_jobs()
                if progress and stop == total:
                    with pipeline.sql_client() as sql:
                        table = sql.make_qualified_table_name(f"pending_{name}")
                        keys = ", ".join(sql.escape_column_name(k) for k in version["keys"])
                        query = f"SELECT 1 FROM {table} GROUP BY {keys} HAVING count(*) > 1 LIMIT 1"
                        if sql.execute_sql(query):
                            raise _TotalChanged(f"{name}: 取得したキーが重複しています")
            except (PipelineStepFailed, _TotalChanged) as error:
                # dlt はジェネレーターの例外を ResourceExtractionError で包む。
                cause = error.exception.__cause__ if isinstance(error, PipelineStepFailed) else error
                if not isinstance(cause, _TotalChanged):
                    raise
                if resume or isinstance(error, _TotalChanged):
                    _discard_pending(pipeline, client, name)
                if budget is None:
                    raise _TotalChanged(str(cause)) from error
                logger.info("%s。次回は先頭から取得します", cause)
                return 0
            logger.info("%s: %d〜%d / %d 行", name, offset + 1, stop, total)
            if not progress or stop < total:
                return budget

        rows = _pending_rows(pipeline, f"pending_{name}", total)
        ready.append(_resource(name, version, rows, metadata=metadata))

    pipeline.run(estat_source(app_id=client.app_id, tables=ready)).raise_on_failed_jobs()
    with pipeline.sql_client() as sql:
        for name in group:
            table = sql.make_qualified_table_name(f"pending_{name}")
            sql.execute_sql(f"DELETE FROM {table}")
    return budget


def load_tables(pipeline, app_id: str, tables_config: dict):
    """直前の getStatsList の更新日と、全件を取り込んだときの更新日を比べる。"""
    tables = tables_config["tables"]
    always = []
    for t in tables:
        if t.get("incremental"):
            continue
        if t["name"] == RESOURCE_NAME:
            resource = sales_resource(app_id, t)
        else:
            resource = estat_table(
                stats_data_id=t["statsDataId"],
                table_name=t["name"],
                app_id=app_id,
                **t.get("api_params", {}),
            )
        always.append(resource.add_map(drop_stat_inf))
    if always:
        pipeline.run(estat_source(app_id=app_id, tables=always)).raise_on_failed_jobs()

    with pipeline.sql_client() as sql:
        catalog = sql.make_qualified_table_name("stats_list")
        dates = dict(sql.execute_sql(f"SELECT aid, updated_date FROM {catalog}"))
        existing = {
            name
            for (name,) in sql.execute_sql(
                "SELECT table_name FROM information_schema.tables WHERE table_schema = %s",
                pipeline.dataset_name,
            )
        }

    state = dlt.current.source_state("estat")
    loaded = state.get("loaded_tables", {})
    pending = state.get("pending", {})
    changed = {}
    for t in tables:
        if not t.get("incremental"):
            continue
        name, sid = t["name"], t["statsDataId"]
        date = dates.get(sid)
        if not isinstance(date, str) or not date.strip():
            raise ValueError(f"{sid}: 統計表の更新日が不明です")
        params = {"replaceSpChars": "2", **t.get("api_params", {})}
        if "initial_time" in t:
            params["cdTimeFrom"] = t["initial_time"]
        version = {"id": sid, "updated_date": date, "params": params, "keys": t.get("merge_keys")}
        if name not in existing or version != loaded.get(name):
            changed.setdefault(t.get("refresh_group", name), {})[name] = version

    # 分割中の表を先に完了し、初回の取り直しが毎月の更新で後回しにならないようにする。
    def priority(group):
        names = group.keys()
        return (names <= existing, names.isdisjoint(pending), names <= loaded.keys())

    budget = MAX_REQUESTS
    client = EstatApiClient(app_id=app_id)
    try:
        for group in sorted(changed.values(), key=priority):
            if not group.keys() <= existing:
                # dbt が全表を参照するので、新設表を含む組には上限を設けない。
                try:
                    _load_group(pipeline, client, group, None)
                except _TotalChanged:
                    # 同じ回に一度だけやり直し、不安定な原典を無限に取得しない。
                    _load_group(pipeline, client, group, None)
            elif budget:
                budget = _load_group(pipeline, client, group, budget)
    finally:
        client.close()

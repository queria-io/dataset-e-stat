"""サービス産業動態統計調査の月次売上高を、完全な応答を確認してから置き換える。"""

import math
import os
import re
from collections import defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import dlt
import duckdb
from estat_api_dlt_helper.api.client import EstatApiClient
from estat_api_dlt_helper.parser.response_parser import parse_response
from requests import RequestException

RESOURCE_NAME = "service_industry_sales_monthly"
FIRST_MONTH = date(2025, 1, 1)
INDUSTRY_COUNT = 48
UNIT = "百万円"
TIME_CODE = re.compile(r"([0-9]{4})(?:00|90)(0[1-9]|1[0-2])\2")


def survey_month(code: str) -> date:
    match = TIME_CODE.fullmatch(code)
    if not match:
        raise ValueError(f"{RESOURCE_NAME}: 月次の時間軸コードが不正です: {code!r}")
    return date(int(match[1]), int(match[2]), 1)


def previous_months() -> set[date]:
    working = os.environ.get("FDL_WORKING")
    if not working or not Path(working).exists():
        return set()

    from shared.scripts.fdl_read import refresh

    catalog = working.replace("'", "''")
    data_path = os.environ.get("FDL_DATA_PATH", "").replace("'", "''")
    options = f", DATA_PATH '{data_path}', OVERRIDE_DATA_PATH true" if data_path else ""
    with duckdb.connect() as con:
        con.execute("INSTALL ducklake; LOAD ducklake; INSTALL sqlite; LOAD sqlite; INSTALL httpfs; LOAD httpfs")
        refresh(con)
        con.execute(f"ATTACH 'ducklake:sqlite:{catalog}' AS previous (READ_ONLY{options})")
        if not con.execute(
            "SELECT count(*) FROM information_schema.tables WHERE table_catalog = 'previous' "
            "AND table_schema = 'service_industry' AND table_name = 'sales_by_industry_monthly'"
        ).fetchone()[0]:
            return set()
        rows = con.execute("SELECT DISTINCT time FROM previous.service_industry.sales_by_industry_monthly").fetchall()
        return {survey_month(code) for (code,) in rows}


def latest_required_month(today: date) -> date:
    # 速報は原則として調査月の翌々月下旬まで。e-Stat への掲載を含めて翌月7日まで待つ。
    cutoff = today - timedelta(days=7)
    year, month_index = divmod(cutoff.year * 12 + cutoff.month - 1 - 3, 12)
    return date(year, month_index + 1, 1)


def normalize_units(axes: list[dict], values: list[dict]) -> None:
    tab = next(axis["CLASS"] for axis in axes if axis["@id"] == "tab")
    items = tab if isinstance(tab, list) else [tab]
    metadata_unit = next(item.get("@unit") for item in items if item["@code"] == "001")
    if metadata_unit not in (None, "", UNIT):
        raise ValueError(f"{RESOURCE_NAME}: 表章項目の単位が百万円ではありません: {metadata_unit!r}")
    for row in values:
        # helper は先頭行にある属性だけを列にする。行ごとに検証してから単位を補う。
        unit = row.get("@unit")
        if unit in (None, ""):
            unit = metadata_unit
        if unit != UNIT:
            raise ValueError(f"{RESOURCE_NAME}: 売上高の単位を百万円と確認できません: {unit!r}")
        row["@unit"] = unit


def validate_snapshot(batches, previous: set[date], today: date) -> None:
    industries_by_month = defaultdict(set)
    codes_by_month = defaultdict(set)
    for batch in batches:
        for row in batch.select(["tab", "cat01", "area", "time", "value"]).to_pylist():
            month = survey_month(row["time"])
            industry = row["cat01"]
            if row["tab"] != "001" or row["area"] != "00000" or not re.fullmatch(r"[0-9]{5}", industry or ""):
                raise ValueError(f"{RESOURCE_NAME}: 表章項目・地域・産業区分コードが不正です")
            if industry in industries_by_month[month]:
                raise ValueError(f"{RESOURCE_NAME}: {month:%Y-%m} の産業区分 {industry} が重複しています")
            value = row["value"]
            if value is None or not math.isfinite(value) or value < 0 or not value.is_integer():
                raise ValueError(f"{RESOURCE_NAME}: {month:%Y-%m} の産業区分 {industry} の売上高が不正です")
            industries_by_month[month].add(industry)
            codes_by_month[month].add(row["time"])

    months = set(industries_by_month)
    if not months:
        raise ValueError(f"{RESOURCE_NAME}: 応答に売上高がありません")
    missing = previous - months
    if missing:
        raise ValueError(f"{RESOURCE_NAME}: 取り込み済みの月が欠けています: "
                         + ", ".join(f"{month:%Y-%m}" for month in sorted(missing)))
    first, last = min(months), max(months)
    required = latest_required_month(today)
    if last < required:
        raise ValueError(f"{RESOURCE_NAME}: 最新月 {last:%Y-%m} が公表時期の下限 {required:%Y-%m} より前です")
    expected_count = (last.year - FIRST_MONTH.year) * 12 + last.month - FIRST_MONTH.month + 1
    if first != FIRST_MONTH or len(months) != expected_count or last > today:
        raise ValueError(f"{RESOURCE_NAME}: {FIRST_MONTH:%Y-%m} から {last:%Y-%m} の暦月が連続していません")
    for month, industries in industries_by_month.items():
        if len(industries) != INDUSTRY_COUNT or len(codes_by_month[month]) != 1:
            raise ValueError(f"{RESOURCE_NAME}: {month:%Y-%m} の産業区分または速報・確報の構成が不正です")


def sales_resource(app_id: str, table: dict):
    @dlt.resource(
        name=RESOURCE_NAME,
        write_disposition="replace",
        schema_contract={"tables": "evolve", "columns": "evolve", "data_type": "freeze"},
    )
    def sales():
        previous = previous_months()
        batches = []
        client = EstatApiClient(app_id=app_id)
        try:
            for response in client.get_stats_data_generator(
                table["statsDataId"], **table["api_params"], replaceSpChars="2"
            ):
                result = response["GET_STATS_DATA"]
                if result["RESULT"]["STATUS"] != 0:
                    raise ValueError(f"{RESOURCE_NAME}: e-Stat API ステータス {result['RESULT']['STATUS']}")
                data = result["STATISTICAL_DATA"]
                values = data.get("DATA_INF", {}).get("VALUE", [])
                if not values:
                    raise ValueError(f"{RESOURCE_NAME}: 応答に売上高がありません")
                normalize_units(data["CLASS_INF"]["CLASS_OBJ"], values)
                batches.append(parse_response(response))
        except RequestException as error:
            raise RuntimeError(f"{RESOURCE_NAME}: e-Stat API の取得に失敗しました ({type(error).__name__})") from None
        finally:
            client.close()
        validate_snapshot(batches, previous, datetime.now(ZoneInfo("Asia/Tokyo")).date())
        yield from batches

    return sales

"""警察庁「交通事故統計月報」表4-1の取得（getDataCatalog + CSV）。"""

import csv
import io
import json
import logging
import re
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlencode, urlsplit
from urllib.request import Request, urlopen

import pyarrow as pa
import pyarrow.parquet as pq

from pipelines import EstatStatus, source_file

logger = logging.getLogger("pipelines")

CATALOG_URL = "https://api.e-stat.go.jp/rest/3.0/app/json/getDataCatalog"
LIST_URL = "https://www.e-stat.go.jp/stat-search/files?layout=dataset&toukei=00130002&tstat=000001032727"
DOWNLOAD_URL = "https://www.e-stat.go.jp/stat-search/file-download?fileKind=1&statInfId="
TABLE_NAME = "都道府県別交通事故発生状況（月中）"
FIRST_YEAR = 2021
# 初回の Apply でも、実 CSV で確認済みの月を欠いたまま公開しない。
VERIFIED_THROUGH = date(2026, 10, 1)
CATALOG_ATTEMPTS = 5
HEADER = [
    "地域コード", "管区・支局", "都道府県・方面本部",
    "件", "増減数", "増減率", "人", "増減数", "増減率", "順位", "人", "増減数", "増減率",
]
MEASURES = (
    ["交通事故件数（速報値）"] * 3
    + ["死者数（確定値）"] * 4
    + ["負傷者数（速報値）"] * 3
)
PREFECTURE_NAMES = (
    "北海道 青森 岩手 宮城 秋田 山形 福島 茨城 栃木 群馬 埼玉 千葉 東京 神奈川 新潟 富山 石川 福井 山梨 長野 "
    "岐阜 静岡 愛知 三重 滋賀 京都 大阪 兵庫 奈良 和歌山 鳥取 島根 岡山 広島 山口 徳島 香川 愛媛 高知 "
    "福岡 佐賀 長崎 熊本 大分 宮崎 鹿児島 沖縄"
).split()
PREFECTURE_CODES = {name: f"{code:02d}" for code, name in enumerate(PREFECTURE_NAMES, 1)}
HOKKAIDO_DISTRICTS = {"札幌", "函館", "旭川", "釧路", "北見"}
# 原表で県名とコードが食い違う実ファイル。標準のコードを受け付けるので、配布元の訂正にも対応する。
MIYAGI_CODE_07 = {
    "000032112267", "000032127741", "000032128411", "000032138133", "000032148421",
    "000032172762", "000032177965", "000032191131", "000032201366", "000032206729", "000032220940",
}
IWATE_CODE_04 = {"000032201366", "000032206729", "000032220940"}
SCHEMA = pa.schema(
    [
        ("month", pa.date32()),
        ("prefecture_code", pa.string()),
        ("source_region_code", pa.string()),
        ("source_prefecture_name", pa.string()),
        ("accident_count_provisional", pa.int64()),
        ("fatality_count_final", pa.int64()),
        ("injured_count_provisional", pa.int64()),
        ("stat_infid", pa.string()),
        ("source_sha256", pa.string()),
    ]
)


def _catalog_response(app_id: str, start: int) -> dict:
    params = urlencode(
        {
            "appId": app_id,
            "statsCode": "00130002",
            "searchWord": TABLE_NAME,
            "dataType": "CSV",
            "limit": 100,
            "startPosition": start,
        }
    )
    request = Request(f"{CATALOG_URL}?{params}", headers={"User-Agent": source_file.USER_AGENT})
    for attempt in range(CATALOG_ATTEMPTS):
        try:
            with urlopen(request, timeout=120) as res:
                return json.load(res)["GET_DATA_CATALOG"]
        except HTTPError as error:
            reason = f"HTTP {error.code}"
            retryable = error.code == 429 or 500 <= error.code < 600
        except (OSError, HTTPException) as error:
            reason = type(error).__name__
            retryable = True
        except (ValueError, KeyError):
            reason = "応答の形式が不正"
            retryable = False
        # URL と元の例外には appId が含まれ得る。
        if not retryable or attempt == CATALOG_ATTEMPTS - 1:
            raise RuntimeError(f"表4-1の getDataCatalog の取得に失敗: {reason}")
        delay = 2 ** attempt
        logger.warning("  表4-1の getDataCatalog: %s、%d秒後に再試行", reason, delay)
        time.sleep(delay)


def catalog_pages(app_id: str):
    start = 1
    while True:
        body = _catalog_response(app_id, start)
        status = body["RESULT"]["STATUS"]
        if not isinstance(status, int):
            raise RuntimeError("表4-1の getDataCatalog: STATUS が不正")
        if status == EstatStatus.NO_DATA:
            return
        if status not in (EstatStatus.OK, EstatStatus.PARTIAL):
            raise RuntimeError(f"表4-1の getDataCatalog: status={status}")
        listing = body["DATA_CATALOG_LIST_INF"]
        items = listing.get("DATA_CATALOG_INF") or []
        yield from [items] if isinstance(items, dict) else items
        next_key = listing.get("RESULT_INF", {}).get("NEXT_KEY")
        if not next_key:
            return
        try:
            next_position = int(next_key)
        except (ValueError, TypeError):
            raise RuntimeError("表4-1の getDataCatalog: NEXT_KEY が不正") from None
        if next_position <= start:
            raise RuntimeError(f"表4-1の NEXT_KEY {next_position} が startPosition {start} から進まない")
        start = next_position


def expected_months(through: date) -> set[date]:
    # 警察庁の月報は1～11月。12月末は別資料に案内される。
    return {
        date(year, month, 1)
        for year in range(FIRST_YEAR, through.year + 1) for month in range(1, 12)
        if date(year, month, 1) <= through
    }


def select_files(items, today: date, *, required_months: set[date] | None = None) -> dict[date, str]:
    """公開側の日付で月ごとの CSV を選ぶ。日付で決まらない場合は停止する。"""
    candidates: dict[date, set[tuple[date, date, str]]] = {}
    for item in items:
        title = (item.get("DATASET") or {}).get("TITLE") or {}
        if title.get("TABULATION_CATEGORY") != "交通事故統計月報" or title.get("CYCLE") != "月次":
            continue
        resources = (item.get("RESOURCES") or {}).get("RESOURCE") or []
        for resource in [resources] if isinstance(resources, dict) else resources:
            table = resource.get("TITLE") or {}
            if (table.get("TABLE_NO"), table.get("TABLE_NAME"), resource.get("FORMAT")) != ("4-1", TABLE_NAME, "CSV"):
                continue
            year, month = divmod(int(title["SURVEY_DATE"]), 100)
            if year < FIRST_YEAR:
                continue
            period = date(year, month, 1)
            url = urlsplit(resource["URL"])
            query = parse_qs(url.query)
            ids = query.get("statInfId", [])
            if (
                (url.scheme, url.netloc, url.path) != ("https", "www.e-stat.go.jp", "/stat-search/file-download")
                or query.get("fileKind") != ["1"]
                or len(ids) != 1
                or re.fullmatch(r"[0-9]{12}", ids[0]) is None
            ):
                raise ValueError(f"{period:%Y-%m}: 表4-1の CSV の URL が不正")
            modified = date.fromisoformat(resource["LAST_MODIFIED_DATE"])
            released = date.fromisoformat(resource["RELEASE_DATE"])
            candidates.setdefault(period, set()).add((modified, released, ids[0]))

    files = {}
    for period, choices in sorted(candidates.items()):
        newest = max((modified, released) for modified, released, _ in choices)
        winners = {file_id for modified, released, file_id in choices if (modified, released) == newest}
        if len(winners) != 1:
            raise ValueError(f"{period:%Y-%m}: 同じ公開・更新日の CSV が複数ある: {sorted(winners)}")
        files[period] = winners.pop()
    if len(set(files.values())) != len(files):
        raise ValueError("表4-1の同一ファイル ID が複数月にある")

    latest = max(files, default=None)
    expected = (required_months or set()) | (expected_months(latest) if latest else set())
    if missing := expected - files.keys():
        labels = ", ".join(period.strftime("%Y-%m") for period in sorted(missing))
        raise ValueError(
            f"表4-1の CSV が見つからない調査月: {labels}。"
            "e-Stat の掲載と CSV の提供を確認し、対象月が復旧してから再実行してください"
        )
    if latest is None:
        raise ValueError("表4-1の CSV が見つからない")
    lag = (today.year - latest.year) * 12 + today.month - latest.month
    max_lag = 4 if latest.month == 11 else 3
    if not 0 <= lag <= max_lag:
        raise ValueError(f"表4-1の最新月 {latest:%Y-%m} が {today:%Y-%m} から想定外の範囲にある")
    return files


def _counts(row: list[str]) -> tuple[int, int, int]:
    values = [row[index].strip() for index in (3, 6, 10)]
    if not all(re.fullmatch(r"(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)", value) for value in values):
        raise ValueError(f"{row[:3]}: 件数・人数が欠損しているか不正: {values}")
    return tuple(int(value.replace(",", "")) for value in values)


def _parse_csv(body: bytes, month: date, stat_infid: str, sha256: str) -> list[dict]:
    try:
        source = body.decode("utf-8-sig")
    except UnicodeDecodeError:
        source = body.decode("cp932")
    rows = list(csv.reader(io.StringIO(source), strict=True))
    period = f"(令和{month.year - 2018}年{month.month}月中)"
    if (
        len(rows) < 4
        or len(rows[0]) != len(HEADER)
        or (rows[0][0], rows[0][11]) != (f"表4-1　{TABLE_NAME}", period)
        or rows[2] != ["", "", "", *MEASURES]
        or rows[3] != HEADER
    ):
        raise ValueError("表4-1の見出し・調査月・速報／確定区分と一致しない")

    output = {}
    districts = {}
    for row in rows[4:]:
        if not any(row) or (row[0].startswith("注　") and not any(row[1:])):
            continue
        if len(row) != len(HEADER):
            raise ValueError("データ行の列数が一致しない")
        code, bureau, name = row[:3]
        if not code and bureau == "北海道" and name in HOKKAIDO_DISTRICTS:
            if name in districts:
                raise ValueError(f"北海道の方面本部が重複: {name}")
            districts[name] = _counts(row)
            continue
        if not code and name == "計" and bureau in {"東北", "関東", "中部", "近畿", "中国", "四国", "九州"}:
            continue
        if code in ("0", "00") and (bureau, name) == ("全国", ""):
            canonical = "00"
        else:
            if (bureau, name) == ("北海道", "計"):
                name = "北海道"
            canonical = PREFECTURE_CODES.get(name)
            allowed = {canonical}
            if name == "宮城" and stat_infid in MIYAGI_CODE_07:
                allowed.add("07")
            if name == "岩手" and stat_infid in IWATE_CODE_04:
                allowed.add("04")
            if canonical is None or code.zfill(2) not in allowed or (name == "北海道" and row[1:3] != ["北海道", "計"]):
                raise ValueError(f"都道府県のコードまたは名称が不正: {row[:3]}")
        if canonical in output:
            raise ValueError(f"地域が重複: {row[:3]}")
        output[canonical] = (code, name or bureau, _counts(row))

    expected = {*PREFECTURE_CODES.values(), "00"}
    if output.keys() != expected:
        raise ValueError(f"不足している地域コード: {sorted(expected - output.keys())}")
    if districts.keys() != HOKKAIDO_DISTRICTS or tuple(map(sum, zip(*districts.values()))) != output["01"][2]:
        raise ValueError("北海道の方面本部の内訳が不足または道計と不一致")
    prefecture_counts = [counts for code, (_, _, counts) in output.items() if code != "00"]
    if tuple(map(sum, zip(*prefecture_counts))) != output["00"][2]:
        raise ValueError("都道府県の合計が全国行と一致しない")

    return [
        {
            "month": month,
            "prefecture_code": code,
            "source_region_code": original,
            "source_prefecture_name": name,
            "accident_count_provisional": counts[0],
            "fatality_count_final": counts[1],
            "injured_count_provisional": counts[2],
            "stat_infid": stat_infid,
            "source_sha256": sha256,
        }
        for code, (original, name, counts) in sorted(output.items())
    ]


def parse_csv(body: bytes, month: date, stat_infid: str, sha256: str) -> list[dict]:
    try:
        return _parse_csv(body, month, stat_infid, sha256)
    except (ValueError, csv.Error) as error:
        raise ValueError(f"表4-1 {month:%Y-%m} ({stat_infid}): {error}") from error


def build_traffic_accident(dest_dir: str, app_id: str) -> None:
    required_months = expected_months(VERIFIED_THROUGH)
    with source_file.previous_catalog() as con:
        if source_file.previous_table_exists(con, "traffic_accident", "accidents_by_prefecture_monthly"):
            previous_months = con.execute(
                "SELECT DISTINCT month FROM previous.traffic_accident.accidents_by_prefecture_monthly"
            ).fetchall()
            required_months.update(row[0] for row in previous_months)
        files = select_files(catalog_pages(app_id), date.today(), required_months=required_months)
        previous = source_file.read_previous_rows(con, "traffic_accident")
    dest = Path(dest_dir)
    dest.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest) as tmp_dir:
        tmp = Path(tmp_dir)

        def fetch_month(item: tuple[date, str]) -> tuple[dict, list[dict]]:
            month, file_id = item
            path = tmp / f"{file_id}.csv"
            source = source_file.fetch(DOWNLOAD_URL + file_id, path, previous, f"{LIST_URL}&stat_infid={file_id}")
            return source, parse_csv(path.read_bytes(), month, file_id, source["sha256"])

        with ThreadPoolExecutor(max_workers=4) as pool:
            fetched, batches = zip(*pool.map(fetch_month, files.items()))

        rows = [row for batch in batches for row in batch]
        pq.write_table(pa.Table.from_pylist(rows, schema=SCHEMA), tmp / "prefecture_monthly.parquet")
        source_file.write(tmp / "source_file.parquet", fetched, previous)
        for name in ("prefecture_monthly.parquet", "source_file.parquet"):
            (tmp / name).replace(dest / name)
    logger.info("  交通事故統計月報 表4-1: %d か月、都道府県 %d 行", len(files), len(rows) - len(files))

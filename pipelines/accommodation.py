"""観光庁「宿泊旅行統計調査」第2表の都道府県別月次集計。"""

import logging
import re
import tempfile
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import date, datetime
from html.parser import HTMLParser
from pathlib import Path
from unicodedata import normalize
from urllib.parse import urljoin
from zoneinfo import ZoneInfo

import pyarrow as pa
import pyarrow.parquet as pq
from openpyxl import load_workbook

from pipelines import source_file
from pipelines.energy_consumption import PREFECTURES
from shared.fetch import fetch

logger = logging.getLogger("pipelines")

ORIGIN = "https://www.mlit.go.jp"
LIST_URL = ORIGIN + "/kankocho/tokei_hakusyo/shukuhakutokei.html"
ARCHIVE_URL = ORIGIN + "/kankocho/tokei_hakusyo/shukuhakutokei/kako_2jisokuho.html"
FIRST_YEAR = 2015
FIRST_REQUIRED_LATEST = date(2026, 9, 1)
FIRST_REQUIRED_FINAL_YEAR = 2025
PREFECTURE_CODES = {name: f"{code:02d}" for code, name in enumerate(PREFECTURES, 1)}
PRELIMINARY_LABEL = re.compile(r"([0-9]{4})年\([^)]*\)([0-9]{1,2})月分\(第2次速報値\)集計結果")
FINAL_LABEL = re.compile(r"([0-9]{4})年\([^)]*\)1月[~～]12月分\(年の確定値\)集計結果")
YEAR_MONTH = re.compile(r"(平成|令和)(元|[0-9]+)年([0-9]{1,2})月")
SCHEMA = pa.schema(
    [
        ("month", pa.date32()),
        ("prefecture_code", pa.string()),
        ("guest_nights", pa.int64()),
        ("foreign_guest_nights", pa.int64()),
        ("release_status", pa.string()),
        ("source_url", pa.string()),
        ("source_sha256", pa.string()),
    ]
)


@dataclass(frozen=True)
class Release:
    # 年確定のブックは12か月分、第2次速報は当月分を持つ。
    period: date
    status: str
    url: str
    page_url: str

    @property
    def months(self) -> tuple[date, ...]:
        if self.status == "final":
            return tuple(date(self.period.year, month, 1) for month in range(1, 13))
        return (self.period,)


def compact(value: object) -> str:
    return re.sub(r"\s+", "", normalize("NFKC", str(value))) if value is not None else ""


class Links(HTMLParser):
    def __init__(self, html: str):
        super().__init__()
        self.links = []
        self.href = None
        self.parts = []
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.href = dict(attrs).get("href")
            self.parts = []

    def handle_data(self, data):
        if self.href is not None:
            self.parts.append(data)

    def handle_endtag(self, tag):
        if tag == "a" and self.href is not None:
            self.links.append((self.href.strip(), compact("".join(self.parts)).split("[Excel:", 1)[0]))
            self.href = None


def parse_releases(html: str, page_url: str) -> list[Release]:
    releases = []
    for href, label in Links(html).links:
        url = urljoin(page_url, href)
        if not re.fullmatch(re.escape(ORIGIN) + r"/kankocho/content/[0-9]+\.xlsx", url):
            continue
        if match := FINAL_LABEL.fullmatch(label):
            releases.append(Release(date(int(match[1]), 1, 1), "final", url, page_url))
        elif match := PRELIMINARY_LABEL.fullmatch(label):
            releases.append(Release(date(int(match[1]), int(match[2]), 1), "second_preliminary", url, page_url))
    return releases


def _page(url: str) -> str:
    return fetch(url, user_agent=source_file.USER_AGENT).decode("utf-8")


def discover_releases(today: date) -> list[Release]:
    releases = parse_releases(_page(LIST_URL), LIST_URL)
    previous_year = today.year - 1
    if not any(release.status == "final" and release.period.year == previous_year for release in releases):
        previous_months = {
            release.period.month for release in releases
            if release.status == "second_preliminary" and release.period.year == previous_year
        }
        if len(previous_months) < 12:
            archives = {
                urljoin(ARCHIVE_URL, href) for href, label in Links(_page(ARCHIVE_URL)).links
                if label == f"第2次速報値({previous_year}年)"
            }
            if len(archives) > 1 or any(not url.startswith(ORIGIN + "/kankocho/") for url in archives):
                raise ValueError(f"{previous_year}年の第2次速報アーカイブ URL が不正")
            for url in archives:
                releases.extend(parse_releases(_page(url), url))
    return releases


def select_releases(releases: list[Release], today: date) -> list[Release]:
    candidates = defaultdict(list)
    final_years = set()
    for release in releases:
        if release.period.year < FIRST_YEAR:
            continue
        if release.status == "final":
            final_years.add(release.period.year)
        for month in release.months:
            candidates[month].append(release)

    # 公表済みの年確定が一覧から消えた場合に過去の速報へ戻さない。
    missing_years = set(range(FIRST_YEAR, FIRST_REQUIRED_FINAL_YEAR + 1)) - final_years
    if missing_years:
        raise ValueError(f"年確定ファイルが不足: {sorted(missing_years)}")

    last = max(candidates)
    lag = (today.year - last.year) * 12 + today.month - last.month
    if last < FIRST_REQUIRED_LATEST or not 1 <= lag <= 3:
        raise ValueError(f"最新の調査月 {last:%Y-%m} が想定範囲外（実行日 {today}）")
    selected = {}
    for year in range(FIRST_YEAR, last.year + 1):
        for number in range(1, 13):
            month = date(year, number, 1)
            if month > last:
                break
            choices = candidates.get(month, [])
            finals = [release for release in choices if release.status == "final"]
            winners = {release.url: release for release in finals or choices}
            if len(winners) != 1:
                raise ValueError(f"{month:%Y-%m}: 対象ファイルが不足または重複: {sorted(winners)}")
            release = next(iter(winners.values()))
            if release.url in selected and selected[release.url].period != release.period:
                raise ValueError(f"同一 URL が複数の公表期間に記載: {release.url}")
            selected[release.url] = release
    return list(selected.values())


def _count(value: object) -> int | None:
    if compact(value) == "-":
        return None
    if type(value) is int and value >= 0:
        return value
    raise ValueError(f"不正な延べ宿泊者数: {value!r}")


def parse_sheet(sheet, month: date) -> dict[str, tuple[int | None, int | None]]:
    rows = iter(sheet.values)
    title, units, _, header, _, _, national = (tuple(map(compact, next(rows))) for _ in range(7))
    period = YEAR_MONTH.fullmatch(national[0])
    if not period:
        raise ValueError(f"調査月の表記が不正: {national[0]!r}")
    year = {"平成": 1988, "令和": 2018}[period[1]] + (1 if period[2] == "元" else int(period[2]))
    foreign_columns = [i for i, name in enumerate(header) if name == "うち外国人延べ宿泊者数1)"]
    if (
        date(year, int(period[3]), 1) != month
        or not title[0].startswith("第2表")
        or not title[0].endswith("別延べ宿泊者数")
        or "(人泊)" not in units
        or not header[0].startswith("施設所在地(47区分")
        or header[1] != "延べ宿泊者数1)"
        or len(foreign_columns) != 1
    ):
        raise ValueError("第2表の調査月・見出し・単位が一致しない")

    output = {}
    foreign_column = foreign_columns[0]
    for row in rows:
        label = compact(row[0])
        region = re.fullmatch(r"([0-9]{2})?(.*)", label)
        original_code, name = region.groups()
        code = PREFECTURE_CODES.get(name)
        if code is None:
            if original_code and int(original_code) in range(1, 48):
                raise ValueError(f"都道府県コードに対応しない名称: {label!r}")
            continue
        if original_code not in (None, code) or code in output:
            raise ValueError(f"都道府県名とコードの不一致または重複: {label!r}")
        total, foreign = _count(row[1]), _count(row[foreign_column])
        if total is not None and foreign is not None and foreign > total:
            raise ValueError(f"{label}: 外国人延べ宿泊者数が総数を超えている")
        output[code] = (total, foreign)
    if output.keys() != set(PREFECTURE_CODES.values()):
        raise ValueError(f"不足している都道府県: {sorted(set(PREFECTURE_CODES.values()) - output.keys())}")
    return output


def parse_workbook(path: Path, release: Release, sha256: str) -> list[dict]:
    with path.open("rb") as file:
        book = load_workbook(file, read_only=True, data_only=True)
        try:
            output = []
            for month in release.months:
                sheet = f"第2表({month.month}月)"
                try:
                    values = parse_sheet(book[sheet], month)
                except (ValueError, KeyError, IndexError, StopIteration, RuntimeError) as error:
                    raise ValueError(f"{release.url} の {month:%Y-%m} の第2表を読めない: {error}") from error
                output.extend(
                    {
                        "month": month,
                        "prefecture_code": code,
                        "guest_nights": total,
                        "foreign_guest_nights": foreign,
                        "release_status": release.status,
                        "source_url": release.url,
                        "source_sha256": sha256,
                    }
                    for code, (total, foreign) in values.items()
                )
            return output
        finally:
            book.close()


def build_accommodation(dest_dir: str) -> None:
    today = datetime.now(ZoneInfo("Asia/Tokyo")).date()
    releases = select_releases(discover_releases(today), today)
    previous = source_file.previous_rows("accommodation")
    dest = Path(dest_dir)
    dest.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest) as tmp_dir:
        tmp = Path(tmp_dir)

        def fetch_release(release: Release) -> tuple[dict, list[dict]]:
            path = tmp / release.url.rsplit("/", 1)[1]
            source = source_file.fetch(release.url, path, previous, release.page_url)
            return source, parse_workbook(path, release, source["sha256"])

        with ThreadPoolExecutor(max_workers=4) as pool:
            fetched, batches = zip(*pool.map(fetch_release, releases))

        rows = [row for batch in batches for row in batch]
        pq.write_table(pa.Table.from_pylist(rows, schema=SCHEMA), tmp / "prefecture_monthly.parquet")
        source_file.write(tmp / "source_file.parquet", fetched, previous)
        for name in ("prefecture_monthly.parquet", "source_file.parquet"):
            (tmp / name).replace(dest / name)
    logger.info("  宿泊旅行統計調査 第2表: %d ファイル、%d か月、%d 行", len(releases), len(rows) // 47, len(rows))

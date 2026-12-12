"""観光庁「宿泊旅行統計調査」第2表の都道府県別月次集計。"""

import logging
import os
import re
import shutil
import tempfile
from calendar import monthrange
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import date, datetime, timedelta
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
WORKBOOK_URL = re.compile(re.escape(ORIGIN) + r"/kankocho/(?:[a-z0-9_]+/)*content/[0-9]+\.xlsx")
FIRST_YEAR = 2015
FIRST_REQUIRED_LATEST = date(2026, 9, 1)
FIRST_REQUIRED_FINAL_YEAR = 2025
PREFECTURE_CODES = {name: f"{code:02d}" for code, name in enumerate(PREFECTURES, 1)}
PRELIMINARY_LABEL = re.compile(r"([0-9]{4})年\([^)]*\)([0-9]{1,2})月分\(第2次速報値\)集計結果")
FINAL_LABEL = re.compile(r"([0-9]{4})年\([^)]*\)1月[~～]12月分\(年の確定値\)集計結果")
YEAR_MONTH = re.compile(r"(平成|令和)(元|[0-9]+)年([0-9]{1,2})月")
CORRECTION_SUFFIX = re.compile(r"\((?:[0-9]{4}年[0-9]{1,2}月[0-9]{1,2}日)?(?:訂正|修正)(?:版|済)?\)")
TRANSPORT_REGIONS = re.compile(r"運輸局等\(再掲\)(?:[0-9]+\))?")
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

    @property
    def filename(self) -> str:
        return f"{self.period:%Y-%m}-{self.status}.xlsx"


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
        if not WORKBOOK_URL.fullmatch(url):
            continue
        title, separator, suffix = label.partition("集計結果")
        if separator and CORRECTION_SUFFIX.fullmatch(suffix):
            label = title + separator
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


def next_release_deadline(last: date) -> date:
    # 次の調査月の第2次速報は概ね2か月後の月末。2026年4月分は6月30日の
    # 予定から7月6日に延期されたため、暦の月末から7日間はページ更新を待つ。
    year, month_index = divmod(last.year * 12 + last.month - 1 + 3, 12)
    month = month_index + 1
    return date(year, month, monthrange(year, month)[1]) + timedelta(days=7)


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
    if last < FIRST_REQUIRED_LATEST or last >= today.replace(day=1) or today > next_release_deadline(last):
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


def previous_coverage() -> list[tuple[date, str]]:
    if not os.environ.get("FDL_WORKING"):
        return []
    import duckdb

    with duckdb.connect() as con:
        source_file.attach_working_catalog(con)
        exists = con.execute(
            "SELECT EXISTS (SELECT 1 FROM information_schema.tables "
            "WHERE table_catalog = 'previous' AND table_schema = 'accommodation' "
            "AND table_name = 'guest_nights_by_prefecture_monthly')"
        ).fetchone()[0]
        if not exists:
            return []
        return con.execute(
            "SELECT DISTINCT month, release_status FROM previous.accommodation.guest_nights_by_prefecture_monthly"
        ).fetchall()


def check_previous_coverage(releases: list[Release], previous: list[tuple[date, str]]) -> None:
    incoming = {month: release.status for release in releases for month in release.months}
    missing = sorted({month for month, _ in previous if month not in incoming})
    downgraded = sorted({
        month for month, status in previous if status == "final" and incoming.get(month) == "second_preliminary"
    })
    if missing or downgraded:
        raise ValueError(
            "宿泊旅行統計調査の前回収録分を保全できない: "
            f"欠月 {[month.strftime('%Y-%m') for month in missing]}、"
            f"確定から速報への逆戻り {[month.strftime('%Y-%m') for month in downgraded]}"
        )


def _count(value: object) -> int | None:
    if compact(value) == "-":
        return None
    if type(value) is int and value >= 0:
        return value
    if type(value) is float and value >= 0 and value.is_integer():
        return int(value)
    raise ValueError(f"不正な延べ宿泊者数: {value!r}")


def parse_sheet(sheet, month: date) -> dict[str, tuple[int | None, int | None]]:
    rows = iter(sheet.values)
    title, units, _, header, _, _, national = (next(rows) for _ in range(7))
    title, units, header = (tuple(map(compact, row)) for row in (title, units, header))
    period = YEAR_MONTH.fullmatch(compact(national[0]))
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

    foreign_column = foreign_columns[0]

    def counts(row):
        total, foreign = _count(row[1]), _count(row[foreign_column])
        if foreign is not None and foreign > (total if total is not None else 0):
            raise ValueError(f"{compact(row[0])}: 外国人延べ宿泊者数が総数を超えている")
        return total, foreign

    output = {"00": counts(national)}
    for row in rows:
        label = compact(row[0])
        if TRANSPORT_REGIONS.fullmatch(label):
            break
        region = re.fullmatch(r"([0-9]{2}(?![0-9)]))?(.*)", label)
        original_code, name = region.groups()
        code = PREFECTURE_CODES.get(name)
        if code is None:
            if original_code and int(original_code) in range(1, 48):
                raise ValueError(f"都道府県コードに対応しない名称: {label!r}")
            continue
        if original_code not in (None, code) or code in output:
            raise ValueError(f"都道府県名とコードの不一致または重複: {label!r}")
        output[code] = counts(row)
    missing = set(PREFECTURE_CODES.values()) - output.keys()
    if missing:
        raise ValueError(f"不足している都道府県: {sorted(missing)}")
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


def build_accommodation(dest_dir: str, *, today: date | None = None) -> None:
    today = today or datetime.now(ZoneInfo("Asia/Tokyo")).date()
    releases = select_releases(discover_releases(today), today)
    check_previous_coverage(releases, previous_coverage())
    previous = source_file.previous_rows("accommodation")
    dest = Path(dest_dir)
    dest.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest) as tmp_dir:
        tmp = Path(tmp_dir)

        def fetch_release(release: Release) -> tuple[dict, list[dict]]:
            path = tmp / release.filename
            source = source_file.fetch(release.url, path, previous, release.page_url)
            return source, parse_workbook(path, release, source["sha256"])

        with ThreadPoolExecutor(max_workers=4) as pool:
            fetched, batches = zip(*pool.map(fetch_release, releases))

        rows = [row for batch in batches for row in batch]
        # 2つの入力がそろってから単一のリンクを切り替える。途中の失敗では前回の組を維持する。
        current = dest / "current"
        previous_dir = Path(os.readlink(current)) if current.is_symlink() else None
        generation = Path(tempfile.mkdtemp(prefix="generation-", dir=dest))
        try:
            pq.write_table(pa.Table.from_pylist(rows, schema=SCHEMA), generation / "prefecture_monthly.parquet")
            source_file.write(generation / "source_file.parquet", fetched, previous)
            link = tmp / "current"
            link.symlink_to(generation.name, target_is_directory=True)
            link.replace(current)
        except Exception:
            shutil.rmtree(generation)
            raise
        if previous_dir and previous_dir == Path(previous_dir.name) and previous_dir.name.startswith("generation-"):
            shutil.rmtree(dest / previous_dir, ignore_errors=True)
    months = len(rows) // 48
    logger.info("  宿泊旅行統計調査 第2表: %d ファイル、%d か月、都道府県 %d 行", len(releases), months, months * 47)

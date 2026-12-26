"""政府統計の公表予定 (e-Stat の「公表予定一覧」)。

https://www.e-stat.go.jp/release-calendar?page_month=YYYYMM が 1 か月分の一覧を返す。API には無い。

過去の月の一覧は、時間がたつと行が減る。公表の記録を残すため、取得した行は _source.release_schedule に
積み、最後に一覧で確認した日 (last_seen_on) を付ける。日程が変わると古い日の行は一覧から消えて新しい日の
行が出るので、どの行を残すかは stg で last_seen_on から決める。

リンクの日時 (202701220830) は、日が決まっていない予定では仮の値になる。「2027-01月下旬」は 21 日 0:00、
「2027-02」は 1 日 0:00。公表日は、画面に出る文字から読む。
"""

import calendar
import html
import logging
import re
import time
from datetime import date, datetime, timedelta, timezone

import dlt

from pipelines import source_file
from shared.fetch import fetch

logger = logging.getLogger("pipelines")

URL = "https://www.e-stat.go.jp/release-calendar"
TABLE_NAME = "release_schedule"
JST = timezone(timedelta(hours=9))
# 直近の 3 か月は、公表の後に直された予定も反映する。先の予定は 1 年あまり先まで載る
MONTHS_BACK, MONTHS_AHEAD = 3, 18

ROW = re.compile(
    r'<li class="stat-list-row">\s*<span class="stat-announce-keisaiday">(?P<day>.*?)</span>'
    r'\s*<span class="stat-announce-kikan">(?P<organization>.*?)</span>'
    r'\s*<span class="stat-announce-comment" data-toukei_cd="(?P<code>\d{8})" data-kensakuKouhyou_date="(?P<key>\d{12})">'
    r"\s*<a [^>]*>(?P<title>.*?)</a>",
    re.DOTALL,
)
DAY = re.compile(r"(\d{4})-(\d{2})(?:-(\d{2})(?: (\d{2}:\d{2}))?|月?(上旬|中旬|下旬|末|頃)?(?: \d{2}:\d{2})?)")


def _text(value: str) -> str:
    return " ".join(html.unescape(re.sub(r"<[^>]+>", "", value)).split())


def parse_day(text: str) -> dict:
    """画面の日付を、公表日の範囲 (from・to)・精度・時刻に分ける。"""
    m = DAY.fullmatch(text)
    if m is None:
        raise RuntimeError(f"公表予定の日付の形が想定と違う: {text!r}")
    year, month = int(m[1]), int(m[2])
    last = calendar.monthrange(year, month)[1]
    if m[3]:
        first = to = int(m[3])
        precision = "day"
    else:
        first, to, precision = {
            "上旬": (1, 10, "ten_days"),
            "中旬": (11, 20, "ten_days"),
            "下旬": (21, last, "ten_days"),
            "末": (21, last, "month_end"),
        }.get(m[5], (1, last, "month"))
    return {
        "release_from": date(year, month, first),
        "release_to": date(year, month, to),
        "date_precision": precision,
        "release_time": m[4],
    }


def parse_page(page: str) -> list[dict]:
    """1 か月分の一覧の行。行の数がリンクの数と合わなければ止める。"""
    rows = [
        {
            "stat_code": m["code"],
            "release_key": m["key"],
            "title": _text(m["title"]),
            "organization_name": _text(m["organization"]),
            "release_date_text": _text(m["day"]),
            **parse_day(_text(m["day"])),
        }
        for m in ROW.finditer(page)
    ]
    expected = page.count("data-kensakuKouhyou_date=")
    if len(rows) != expected:
        raise RuntimeError(f"公表予定の一覧の構造が想定と違う: {expected} 行のうち {len(rows)} 行しか読めない")
    return rows


def months(today: date) -> list[str]:
    start = today.year * 12 + today.month - 1
    return [f"{n // 12}{n % 12 + 1:02}" for n in range(start - MONTHS_BACK, start + MONTHS_AHEAD + 1)]


def fetch_schedule(today: date) -> list[dict]:
    rows = []
    for month in months(today):
        page = fetch(f"{URL}?page_month={month}", user_agent=source_file.USER_AGENT).decode()
        found = parse_page(page)
        if month == months(today)[MONTHS_BACK] and not found:
            raise RuntimeError(f"今月 ({month}) の公表予定が 1 件も無い")
        rows += found
        time.sleep(1)
    unique = {(r["stat_code"], r["release_key"], r["title"], r["release_date_text"]): r for r in rows}
    return [{**r, "last_seen_on": today} for r in unique.values()]


def load_release_schedule(pipeline) -> None:
    rows = fetch_schedule(datetime.now(JST).date())
    info = pipeline.run(
        dlt.resource(
            rows,
            name=TABLE_NAME,
            write_disposition="merge",
            primary_key=["stat_code", "release_key", "title", "release_date_text"],
            columns={"release_time": {"data_type": "text", "nullable": True}},
        )
    )
    logger.info(f"  {len(rows)} 件: {info}")

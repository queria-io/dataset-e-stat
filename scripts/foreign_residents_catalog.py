"""在留外国人統計 T1 の公式配布一覧。取得処理と週次監視で共用する。"""

import re
from datetime import date
from urllib.request import Request, urlopen

FIRST_PERIOD = date(2024, 6, 30)
PAGE = "https://www.e-stat.go.jp/stat-search/files?toukei=00250012"
DOWNLOAD = "https://www.e-stat.go.jp/stat-search/file-download"

ARTICLE = re.compile(
    r"<article\b[^>]*\bstat-resource_list-item-dataset\b[^>]*>(.*?)</article>", re.DOTALL
)
PAGINATION = re.compile(r'class="stat-paginate-index[^"]*"\s*>(\d+)/(\d+)ページ')
TABLE_NUMBER = re.compile(r"([0-9]{2})-(06|12)-t1")
TITLE_PARTS = re.compile(r'<span class="stat-separator">([^<]+)</span>')
SURVEY_MONTH = re.compile(r"調査年月(?:&nbsp;|\s)*</span>\s*(\d{4})年(\d{1,2})月")
UPDATED = re.compile(r"公開（更新）日(?:&nbsp;|\s)*</span>\s*(\d{4}-\d{2}-\d{2})")
EXCEL = re.compile(r'file-download\?statInfId=([0-9]{12})(?:&amp;|&)fileKind=0"')


def parse_page(html: str, page: int) -> tuple[dict[date, tuple[str, str]], int]:
    articles = ARTICLE.findall(html)
    pagination = set(PAGINATION.findall(html))
    if not articles or len(pagination) != 1:
        raise ValueError(f"e-Stat の配布一覧 {page} ページ目の構造が想定と違う")
    current, last = map(int, pagination.pop())
    if current != page or not page <= last:
        raise ValueError(
            f"e-Stat の配布一覧のページが進まない: 要求 {page}、応答 {current}/{last}"
        )

    releases = {}
    for article in articles:
        parts = TITLE_PARTS.findall(article)
        if not parts:
            raise ValueError(
                f"e-Stat の配布一覧 {page} ページ目に表番号・表題を読めない項目がある"
            )
        number = TABLE_NUMBER.fullmatch(parts[0].strip())
        title = " ".join(parts[1:])
        prefecture_table = (
            "在留外国人統計テーブルデータ" in title and "都道府県別" in title
        )
        if not number and not prefecture_table:
            continue
        survey = SURVEY_MONTH.search(article)
        if not survey:
            raise ValueError(f"e-Stat の T1 の調査年月を読めない: {parts}")
        year, month = map(int, survey.groups())
        if (year, month) < (FIRST_PERIOD.year, FIRST_PERIOD.month):
            continue
        updated, excel = UPDATED.search(article), EXCEL.search(article)
        if (
            not number
            or not prefecture_table
            or not updated
            or not excel
            or number.groups() != (f"{year % 100:02}", f"{month:02}")
        ):
            raise ValueError(f"e-Stat の T1 の配布情報が想定と違う: {parts}")
        period = date(year, month, 30 if month == 6 else 31)
        if period in releases:
            raise ValueError(f"e-Stat の T1 に同一半期の配布が複数ある: {period}")
        releases[period] = excel[1], date.fromisoformat(updated[1]).isoformat()
    return releases, last


def releases() -> dict[date, tuple[str, str]]:
    """一覧の全ページから対象期の (statInfId, 公開・更新日) を取得する。"""
    found = {}
    page = 1
    last = None
    while last is None or page <= last:
        request = Request(
            f"{PAGE}&layout=dataset&page={page}",
            headers={"User-Agent": "dataset-e-stat"},
        )
        with urlopen(request, timeout=30) as response:
            entries, page_count = parse_page(response.read().decode(), page)
        if last is not None and page_count != last:
            raise ValueError("取得中に e-Stat の配布一覧のページ数が変わった")
        if overlap := found.keys() & entries.keys():
            raise ValueError(
                f"e-Stat の T1 に同一半期の配布が複数ある: {sorted(overlap)}"
            )
        found.update(entries)
        last = page_count
        page += 1
    if not found:
        raise ValueError("e-Stat の配布一覧に対象期の T1 が見つからない")
    return found


def changes(spec: dict, found: dict[date, tuple[str, str]]) -> list[str]:
    """各期の追加・差し替え・配布終了を比較する。保全指定済みの配布終了は通知しない。"""
    configured = {
        date.fromisoformat(str(key)): entry for key, entry in spec["periods"].items()
    }
    messages = []
    for period, (infid, updated) in sorted(found.items()):
        entry = configured.get(period)
        if entry is None:
            messages.append(f"- {period} の T1 が公開されました（{infid}, {updated}）")
        elif (entry["stat_infid"], str(entry["published_on"])) != (infid, updated):
            messages.append(f"- {period} の T1 が更新されました（{infid}, {updated}）")
    for period, entry in sorted(configured.items()):
        if period not in found and not entry.get("archived", False):
            messages.append(f"- {period} の T1 が配布一覧にありません")
    return messages

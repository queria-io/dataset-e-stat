"""中間年経済構造統計（試算値）の公表ページの一覧。取得処理と週次監視で共用する。

総務省統計局の事業所母集団データベース研究会のページに、年次フレームの年ごとの
公表ページが並ぶ。令和4年次フレームから同じ方法・同じ様式で公表されている。

https://www.stat.go.jp/info/kenkyu/jsdb/register_index.html
"""

import re
from datetime import timedelta, timezone
from email.utils import parsedate_to_datetime
from urllib.parse import urljoin
from urllib.request import Request, urlopen

INDEX = "https://www.stat.go.jp/info/kenkyu/jsdb/register_index.html"
USER_AGENT = "dataset-e-stat"
# 令和2年次フレーム以前は試算の方法と表の様式が違う
FIRST_YEAR = 2022
JST = timezone(timedelta(hours=9))

RELEASE = re.compile(r'href="([^"]*register_[0-9]+\.html)"[^>]*>\s*令和([0-9０-９]+)年次フレーム集計')


def parse_index(html: str) -> dict[int, str]:
    """一覧のページから {年次フレームの年: 公表ページの URL} を返す。"""
    pages = {2018 + int(era): urljoin(INDEX, href) for href, era in RELEASE.findall(html)}
    pages = {year: url for year, url in pages.items() if year >= FIRST_YEAR}
    if not pages:
        raise ValueError("中間年経済構造統計の一覧に令和4年次フレーム以降の公表ページが無い")
    return dict(sorted(pages.items()))


def table_url(page_html: str, page_url: str, year: int) -> str:
    """公表ページから第1-2表 (事業所に関する集計) の Excel の URL を返す。"""
    name = f"{year}_d1_2.xlsx"
    links = {href for href in re.findall(r'href="([^"]+)"', page_html) if href.endswith("/" + name)}
    if len(links) != 1:
        raise ValueError(f"{page_url}: {name} へのリンクが 1 つに決まらない ({sorted(links)})")
    return urljoin(page_url, links.pop())


def _open(url: str, method: str = "GET"):
    return urlopen(Request(url, headers={"User-Agent": USER_AGENT}, method=method), timeout=60)


def _modified(url: str) -> str:
    with _open(url, "HEAD") as response:
        header = response.headers["Last-Modified"]
    if not header:
        raise ValueError(f"{url}: Last-Modified が無い")
    return parsedate_to_datetime(header).astimezone(JST).date().isoformat()


def releases() -> list[dict]:
    """年ごとの公表ページ・Excel の URL・Excel の更新日 (日本時間)。"""
    with _open(INDEX) as response:
        pages = parse_index(response.read().decode("cp932"))
    found = []
    for year, page_url in pages.items():
        with _open(page_url) as response:
            url = table_url(response.read().decode("cp932"), page_url, year)
        found.append({"year": year, "page_url": page_url, "url": url, "modified": _modified(url)})
    return found


def modified_date(found: list[dict]) -> str:
    return max(r["modified"] for r in found)


def changes(group: dict, found: list[dict]) -> list[str]:
    now = modified_date(found)
    # YAML で引用符を落とすと date になるので、文字列に揃えて比べる
    if now == str(group["catalog_modified_date"]):
        return []
    years = "・".join(str(r["year"]) for r in found)
    return [f"- 中間年経済構造統計（試算値）の Excel（{years}年）: {group['catalog_modified_date']} → {now}"]

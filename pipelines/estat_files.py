"""年ごとの統計表ファイル (Excel) の所在と、都道府県 × 品目の表の読み取り。

水産業 (pipelines/fishery.py)・林業 (pipelines/forestry.py) と、ファイルの所在と取得だけは全国がん登録 (pipelines/cancer_registry.py) が使う。

■ ファイルの所在

出てから変わらない統計表 ID を fishery_forestry_files.yml に年ごとに書く。それより新しい年は、
e-Stat のファイル一覧を新しい順にたどって毎回探す。統計表データベース (getStatsData) は、
年によって表が無い (海面漁業の魚種別は 2019〜2022 年が無い) ので使わない。

■ 表の読み取り

どの表も 1 行が 1 地域、1 列が 1 品目で、見出しは 2〜4 段の結合セル。年によって段数・列の位置・
見出しの分け方 (「魚」「類」を別のセルに書く年がある) が違うので、列の位置では読まない。
列ごとに一番下の見出しだけを取り、品目の親子 (Tree) と順番に突き合わせて決める。知らない見出しが
あれば止める。
"""

import html
import io
import logging
import re
import unicodedata
from collections.abc import Callable, Iterable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import openpyxl
import xlrd
import yaml

from pipelines import check_latest_year, source_file
from pipelines.prefectures import PREFECTURES
from shared.fetch import fetch

logger = logging.getLogger("pipelines")

FILES = Path(__file__).resolve().parent.parent / "fishery_forestry_files.yml"
LIST_URL = "https://www.e-stat.go.jp/stat-search/files"
DOWNLOAD_URL = "https://www.e-stat.go.jp/stat-search/file-download?statInfId={}&fileKind=0"
WORKERS = 4

ARTICLE = re.compile(
    r"<article\b[^>]*\bstat-resource_list-item-dataset\b[^>]*>(.*?)</article>", re.DOTALL
)
PAGES = re.compile(r'class="stat-paginate-index[^"]*"\s*>(\d+)/(\d+)ページ')
SURVEY_YEAR = re.compile(r"調査年月\s*(\d{4})年")
EXCEL = re.compile(r'file-download\?statInfId=([0-9]{12})(?:&amp;|&)fileKind=0"')

TOTALS = {"計", "小計", "合計", "漁獲量計", "合計値"}
# 見出しの行の始まりを決める語。どの表にも、一番上の段にこのどれかがある
HEADER_MARKS = {"都道府県", "全国・都道府県", "魚類", "えび類", "貝類", "針葉樹", "(食料需給表ベースの品目)"}
UNITS = {"t", "kg"}
REGION_LABEL = re.compile(r"^(都道府県|大海区|全国・都道府県|\(食料需給表)")
SYMBOLS = {"-": "-", "x": "x", "X": "x", "…": "…", "...": "…"}

PREFECTURE_CODES = {
    alias: (f"{code:02}000", name)
    for code, name in enumerate(PREFECTURES, start=1)
    for alias in (name, name if name == "北海道" else name[:-1])
}
NATIONWIDE = ("00000", "全国")


def norm(cell) -> str:
    """NFKC にそろえ、空白を除く。"""
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", "" if cell is None else str(cell)))


# --- ファイルの所在 ---------------------------------------------------------


def _page(params: str, page: int) -> str:
    return fetch(f"{LIST_URL}?{params}&layout=dataset&page={page}", user_agent=source_file.USER_AGENT).decode()


def class_files(params: str) -> list[tuple[int, str, str]]:
    """1 年分の一覧の (調査年, 表題, 統計表 ID)。"""
    found, page, last = [], 1, 1
    while page <= last:
        text = _page(params, page)
        pages = set(PAGES.findall(text))
        if len(pages) != 1:
            raise RuntimeError(f"e-Stat のファイル一覧の構造が想定と違う: {params}")
        last = int(pages.pop()[1])
        for article in ARTICLE.findall(text):
            plain = html.unescape(re.sub(r"<[^>]+>", "", article))
            title = norm(plain)
            year, excel = SURVEY_YEAR.search(re.sub(r"\s+", " ", plain)), EXCEL.search(article)
            if year and excel:
                found.append((int(year[1]), title, excel[1]))
        page += 1
    return found


def newer_files(
    stats_code: str, tstat: str, report_class: str, titles: dict[str, re.Pattern], after: int
) -> dict[str, dict[int, str]]:
    """after より後の年の統計表 ID を {表: {年: ID}} で返す。

    確報の一覧 (report_class) は新しい年から並ぶ。after 以前の年に当たるまでたどる。
    """
    top = _page(f"toukei={stats_code}&tstat={tstat}", 1) + fetch(
        f"{LIST_URL}?layout=datalist&toukei={stats_code}&tstat={tstat}&page=1", user_agent=source_file.USER_AGENT
    ).decode()
    classes = list(dict.fromkeys(re.findall(rf"tclass1={report_class}(?:&amp;|&)tclass2=(\d+)", top)))
    if not classes:
        raise RuntimeError(f"e-Stat のファイル一覧に {stats_code} の確報が無い")
    out: dict[str, dict[int, str]] = {name: {} for name in titles}
    for class2 in classes:
        files = class_files(f"toukei={stats_code}&tstat={tstat}&cycle=7&tclass1={report_class}&tclass2={class2}&tclass3val=0")
        if not files or max(year for year, *_ in files) <= after:
            break
        for name, pattern in titles.items():
            hits = {(year, id_) for year, title, id_ in files if pattern.search(title)}
            if len(hits) > 1:
                raise RuntimeError(f"{stats_code} の {name} に当たるファイルが複数ある: {sorted(hits)}")
            out[name] |= dict(hits)
    return out


def yearly_files(
    names: Iterable[str], stats_code: str, tstat: str, report_class: str, titles: dict[str, re.Pattern], lag_years: int
) -> dict[str, dict[int, str]]:
    """表ごとの {年: 統計表 ID}。fishery_forestry_files.yml の年に、新しい年を足す。"""
    known = yaml.safe_load(FILES.read_text(encoding="utf-8"))
    files = {name: dict(known[name]) for name in names}
    after = max(max(years) for years in files.values())
    for name, years in newer_files(stats_code, tstat, report_class, titles, after).items():
        files[name] |= years
    for name, years in files.items():
        if missing := set(range(min(years), max(years) + 1)) - years.keys():
            raise RuntimeError(f"{name} に無い年がある: {sorted(missing)}")
        check_latest_year(max(years), lag_years)
    return files


def known_files(name: str) -> dict[str, str]:
    return yaml.safe_load(FILES.read_text(encoding="utf-8"))[name]


def download(pages: dict[str, str], dest: Path, topic: str) -> dict[str, tuple[bytes, str]]:
    """{統計表 ID: 一覧ページの URL} のファイルを取得して source_file.parquet を書き、{統計表 ID: (中身, sha256)} を返す。"""
    folder = dest / "files"
    folder.mkdir(parents=True, exist_ok=True)
    previous = source_file.previous_rows(topic)

    def get(id_: str) -> dict:
        return source_file.fetch(DOWNLOAD_URL.format(id_), folder / id_, previous, pages[id_])

    with ThreadPoolExecutor(WORKERS) as pool:
        rows = list(pool.map(get, pages))
    source_file.write(dest / "source_file.parquet", rows, previous)
    return {id_: ((folder / id_).read_bytes(), row["sha256"]) for id_, row in zip(pages, rows, strict=True)}


# --- 表の読み取り -----------------------------------------------------------


def sheet(body: bytes) -> list[list]:
    """最初の空でないシートを行のリストで返す。"""
    if body[:2] == b"PK":
        book = openpyxl.load_workbook(io.BytesIO(body), data_only=True, read_only=True)
        sheets = ([list(row) for row in ws.iter_rows(values_only=True)] for ws in book.worksheets)
    else:
        book = xlrd.open_workbook(file_contents=body, logfile=io.StringIO())
        sheets = ([s.row_values(i) for i in range(s.nrows)] for s in book.sheets())
    rows = next(rows for rows in sheets if any(norm(c) for row in rows for c in row))
    width = max(map(len, rows))
    return [row + [None] * (width - len(row)) for row in rows]


class Tree:
    """品目の親子。{親: [子, ...]} で渡す。"""

    def __init__(self, children: dict[str, list[str]], *, aliases: dict[str, str] | None = None, skip: Iterable[str] = ()):
        self.children = children
        self.parent = {c: p for p, cs in children.items() for c in cs}
        self.names = self.parent.keys() | children.keys()
        self.aliases = aliases or {}
        self.skip = set(skip)

    def ancestors(self, name: str) -> list[str]:
        """外側から順の親。"""
        out = []
        while name := self.parent.get(name):
            out.insert(0, name)
        return out

    def resolve(self, labels: list[str]) -> list[str | None]:
        """左から並ぶ見出しを品目名にする。取らない列は None。

        「計」「小計」は、すぐ右の品目で新しく始まるまとまりの合計で、外側のまとまりから順に当てる。
        「その他」は、左の品目と同じまとまりの残り。同じ品目が 2 回目に出たら、そこから先は
        漁獲量の内数 (天然産種苗採捕など) なので読まない。
        """
        out: list[str | None] = [None] * len(labels)
        seen: set[str] = set()
        pending: list[int] = []
        previous = None
        for i, label in enumerate(labels):
            if label in TOTALS:
                pending.append(i)
                continue
            if label in self.skip or REGION_LABEL.match(label):
                continue
            name = self.aliases.get(label, label)
            if name == "その他":
                name = f"その他の{self.parent.get(previous) or previous}" if previous else name
                name = self.aliases.get(name, name)
            if name in seen:
                break
            if name not in self.names:
                raise RuntimeError(f"知らない品目の見出し: {label!r} ({name})")
            opened = [a for a in self.ancestors(name) if a not in seen]
            if len(pending) > len(opened):
                raise RuntimeError(f"「計」の列が {name} の前に {len(pending)} つあり、当てるまとまりが足りない")
            for j, group in zip(pending, opened, strict=False):
                out[j] = group
            pending = []
            seen.update(opened)
            seen.add(name)
            out[i] = previous = name
        return out


def header_labels(rows: list[list], first_data_row: int) -> list[str]:
    """列ごとの一番下の見出し。見出しが無い列は空文字。"""
    top = next(i for i, row in enumerate(rows[:first_data_row]) if HEADER_MARKS & {norm(c) for c in row})
    labels = []
    for column in zip(*rows[top:first_data_row], strict=True):
        cells = [re.sub(r"^\d\)", "", norm(c)) for c in column]
        cells = [c for c in cells if c and c not in UNITS]
        # 「乾しいたけ / (生換算値)」「きくらげ類 / 計」は 2 段で 1 つの見出し
        label = cells[-1] if cells else ""
        if len(cells) > 1 and (label.startswith("(") and label.endswith(")") and not cells[-2].startswith("(")):
            label = cells[-2] + label
        labels.append(label)
    return labels


def area(row: list) -> tuple[str, str] | None:
    """行の地域。全国と 47 都道府県だけを名前で当てる。「01北海道」「全国計」も読む。"""
    for cell in row[:5]:
        name = re.sub(r"^\d+", "", norm(cell))
        if name in ("全国", "全国計"):
            return NATIONWIDE
        if name in PREFECTURE_CODES:
            return PREFECTURE_CODES[name]
    return None


def value(cell) -> tuple[float | None, str | None]:
    """(値, 値が無いことを表す記号)。"""
    text = norm(cell).replace(",", "")
    if text in SYMBOLS:
        return None, SYMBOLS[text]
    if re.fullmatch(r"\d+(\.\d+)?([eE][-+]?\d+)?", text):
        return float(text), None
    raise RuntimeError(f"値が読めない: {cell!r}")


def fill_labels(labels: list[str], data: list, missing: dict[str, list[str]]) -> list[str]:
    """値があるのに見出しの無い列に、見出しを入れる。

    missing は、見出しのセルが空のファイルの {左隣の見出し: [入れる見出し, ...]}。これに無い列は止める。
    """
    out = list(labels)
    labelled = [i for i, label in enumerate(labels) if label and not REGION_LABEL.match(label)]
    todo: list[str] = []
    for i in range(labelled[0], labelled[-1]):
        if out[i]:
            todo = list(missing.get(out[i], []))
        elif norm(data[i]):
            if not todo:
                raise RuntimeError(f"{i + 1} 列目に値があるのに見出しが無い")
            out[i] = todo.pop(0)
    return out


def parse_areas(body: bytes, tree: Tree, *, missing: dict[str, list[str]] | None = None) -> list[dict]:
    """1 行 = 1 地域の表を、地域 × 品目の 1 値 1 行にする。"""
    return parse_table(body, tree.resolve, missing=missing)


def parse_table(
    body: bytes,
    resolve: Callable[[list[str]], list[str | None]],
    *,
    missing: dict[str, list[str]] | None = None,
    total_row: str | None = None,
) -> list[dict]:
    """列の見出しを resolve で品目名にして読む。None の列は取らない。

    total_row は、全国の行の見出しが「全国」でない年の見出し。
    """
    rows = sheet(body)
    areas = [NATIONWIDE if total_row and norm(row[0]) == total_row else area(row) for row in rows]
    first = next(i for i, a in enumerate(areas) if a)
    labels = fill_labels(header_labels(rows, first), rows[first], missing or {})
    filled = [i for i, label in enumerate(labels) if label]
    names = resolve([labels[i] for i in filled])
    columns = [(i, name) for i, name in zip(filled, names, strict=True) if name]
    out, seen = [], set()
    for row, a in zip(rows[first:], areas[first:], strict=True):
        # 47 都道府県の下に、大海区・振興局・県内の海区の行が続く
        if any(re.search(r"(北|中|南|西|海)区$", norm(c)) for c in row[:5]):
            break
        if a is None:
            continue
        if a in seen:
            raise RuntimeError(f"{a[1]} の行が 2 つある")
        seen.add(a)
        for i, name in columns:
            quantity, symbol = value(row[i])
            out.append({"area": a[0], "area_name": a[1], "item": name, "quantity": quantity, "symbol": symbol})
    return out

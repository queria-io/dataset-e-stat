"""特用林産物生産統計調査の、きのこ以外の品目の読み取り (統計表 Excel)。

「特用林産基礎資料」の、たけのこ・ねまがりたけ、わさび、山菜、薬草等、竹、桐、生うるし・木ろう等、
木炭の表から、都道府県別の生産量を取る。2005 年から。取得と書き出しは pipelines/forestry.py。

どの表も 1 行が 1 地域で、見出しは「品目 / 生産量・面積 / 内訳」の 1〜4 段。並び順も段数も年によって
違うので、列ごとに上の段からの見出しを並べ (paths)、品目名と内訳に直す。栽培面積・新植・出荷量の列は
取らない。知らない見出しがあれば止める。

くりとぎんなんは収録しない。くりは 2010〜2019 年の表が無く、ぎんなんは 2009 年までしか無い。
"""

import re

from pipelines import estat_files
from pipelines.estat_files import NATIONWIDE, norm

# 木炭は種類ごとにファイルが分かれる
CHARCOAL = {
    "charcoal_total": "木炭",
    "charcoal_white": "白炭",
    "charcoal_black": "黒炭",
    "charcoal_bamboo": "竹炭",
    "charcoal_powder": "粉炭",
}
# {表: (分類, 表題)}
TABLES = {
    "bamboo_shoots": ("たけのこ・山菜", re.compile(r"たけのこ、ねまがりたけの生産量")),
    "wasabi": ("わさび", re.compile(r"わさびの生産量・面積")),
    "wild_plants": ("たけのこ・山菜", re.compile(r"山菜の生産量")),
    "medicinal_plants": ("薬草", re.compile(r"薬草等の生産量")),
    "bamboo": ("竹", re.compile(r"竹の生産量品目別")),
    "paulownia": ("桐", re.compile(r"桐の生産量・面積")),
    "lacquer": ("うるし・木ろうなど", re.compile(r"生うるし、木ろう等の生産量")),
} | {
    name: (
        "木炭",
        re.compile(rf"木炭(\(.*?\))?の用途別生産量内訳{'合計' if item == '木炭' else item}"),
    )
    for name, item in CHARCOAL.items()
}

# 計の列の品目名と、「その他」の列の品目名
TOTAL = {"wasabi": "わさび", "bamboo": "竹", "paulownia": "桐"}
OTHERS = {
    "wild_plants": "その他の山菜",
    "medicinal_plants": "その他の薬草",
    "bamboo": "その他の竹",
    "paulownia": "その他の桐",
}
ALIASES = {"もうそう竹": "もうそうちく", "椿油": "つばき油"}
ITEMS = {
    "bamboo_shoots": {"たけのこ", "ねまがりたけ"},
    "wasabi": {"わさび", "水わさび", "畑わさび"},
    "wild_plants": {"わらび", "ぜんまい", "乾ぜんまい", "ふき", "うど", "ねまがりたけ", "たらのめ", "あざみ", "さんしょう",
                    "じねんじょ", "つわぶき", "またたび", "ふきのとう", "うわばみそう(みず)", "くさそてつ(こごみ)", "こしあぶら",
                    "もみじがさ(しどけ)", "その他の山菜"},
    "medicinal_plants": {"おうれん", "きはだ皮", "がじゅつ", "くろもじ", "げんのしょうこ", "その他の薬草"},
    "bamboo": {"竹", "まだけ", "もうそうちく", "めだけ", "くろちく", "はちく", "その他の竹"},
    "paulownia": {"桐", "日本桐", "その他の桐"},
    "lacquer": {"木ろう", "生うるし", "つばき油", "竹皮", "しきみ", "さかき"},
}  # fmt: skip
UNITS = {"bamboo": "千束", "paulownia": "m3"}
ITEM_UNITS = {"生うるし": "kg", "つばき油": "kL"}
# しきみとさかきは 2009 年まで本数で公表された
COUNTED_UNTIL = 2009

# 2007 年の山菜 (新潟県) に 2 つ、薬草等 (富山県) に 1 つ、空欄のセルがある。1 ファイルにこの数まで許す
MAX_BLANKS = 2
BLANK = "空欄"

UNIT_LABEL = re.compile(r"(t|トン|kg|ha|m3|千本|kl|キロリットル)$")
MARKS = re.compile(r"^(\d+\)|※)|※$")
NOT_PRODUCTION = {"栽培面積", "面積", "当年次新植", "出荷量", "出荷量のうち", "加工用"}
TOTAL_LABELS = {"計", "小計", "合計", "生産量", "生産量計", "用途別生産量内訳"}
SUBSETS = {
    "人工",
    "天然",
    "根茎",
    "葉柄",
    "工業用",
    "燃料用",
    "農業用",
    "土改材等",
    "その他",
}


def unit_of(table: str, item: str, year: int) -> str:
    if item in ("しきみ", "さかき") and year <= COUNTED_UNTIL:
        return "千本"
    return ITEM_UNITS.get(item) or UNITS.get(table, "t")


def paths(header: list[list]) -> list[tuple[str, ...]]:
    """列ごとの、上の段からの見出し。結合セルの右側の空のセルは、左の見出しで埋める。"""
    width = len(header[0])
    levels = [[UNIT_LABEL.sub("", MARKS.sub("", norm(c))) for c in row] for row in header]
    out: list[list[str]] = [[] for _ in range(width)]
    for row in levels:
        last, parent = "", None
        for i in range(width):
            if tuple(out[i]) != parent:
                last, parent = "", tuple(out[i])
            last = row[i] or last
            out[i].append(last)
    return [tuple(label for label in column if label) for column in out]


def column_of(table: str, path: tuple[str, ...]) -> tuple[str, str | None] | None:
    """見出しを (品目, 内訳) にする。生産量でない列は None。"""
    if not path or "都道府県" in path[0] or NOT_PRODUCTION & set(path):
        return None
    if table in CHARCOAL:
        rest, item = list(path), CHARCOAL[table]
    else:
        head, *rest = path
        if table == "wasabi" and (m := re.fullmatch(r"(.*わさび)\((根茎|葉柄)?[計合]*\)", head)):
            head, rest = m[1], [*([m[2]] if m[2] else []), *rest]
        if head in TOTAL_LABELS and table in TOTAL:
            item = TOTAL[table]
        elif head == "その他":
            item = OTHERS.get(table, head)
        else:
            item = ALIASES.get(head, head)
        if item == "ぎんなん":
            return None
        if item not in ITEMS[table]:
            raise RuntimeError(f"特用林産物の {table} に知らない見出し: {path}")
    subsets = [label for label in rest if label not in TOTAL_LABELS]
    if len(subsets) > 1 or not set(subsets) <= SUBSETS:
        raise RuntimeError(f"特用林産物の {table} に知らない見出し: {path}")
    return item, subsets[0] if subsets else None


def parse(table: str, year: int, body: bytes, sha256: str) -> list[dict]:
    """1 ファイルを、品目 × 内訳 × 地域の 1 値 1 行にする。"""
    rows = estat_files.sheet(body)
    areas = [estat_files.area(row) for row in rows]
    first = next(i for i, a in enumerate(areas) if a)
    # 2019 年までは、全国の行が沖縄県の下にあり、見出しが「計」か「合計」
    if NATIONWIDE not in areas:
        last = max(i for i, a in enumerate(areas) if a)
        total = next(i for i in range(last + 1, len(rows)) if norm(rows[i][0]) in ("計", "合計"))
        areas[total] = NATIONWIDE
    top = max(i for i, row in enumerate(rows[:first]) if any(norm(c) == "都道府県" for c in row))
    # 「都道府県」が 2 段目にある年は、その上の段に品目名がある
    if top and sum(bool(norm(c)) for c in rows[top - 1][1:]) >= 1 and not any("単位" in norm(c) for c in rows[top - 1]):
        top -= 1
    columns = [
        (i, column)
        for i, path in enumerate(paths(rows[top:first]))
        if (column := column_of(table, path)) and any(norm(row[i]) for row, a in zip(rows, areas, strict=True) if a)
    ]
    names = [column for _, column in columns]
    if len(set(names)) != len(names) or not names:
        raise RuntimeError(f"特用林産物の {table} ({year}) の列が重複しているか無い: {names}")
    found = [a for a in areas if a]
    if len(set(found)) != 48:
        raise RuntimeError(f"特用林産物の {table} ({year}) に全国と47都道府県がそろわない: {len(set(found))}")
    out, seen = [], set()
    for row, a in zip(rows, areas, strict=True):
        # 2021 年からは全国の行が 2 つある表がある。同じ値なので 1 つだけ読む
        if a is None or a in seen:
            continue
        seen.add(a)
        for i, (item, subset) in columns:
            quantity, symbol = estat_files.value(row[i]) if norm(row[i]) else (None, BLANK)
            parent = TOTAL.get(table) or ("木炭" if table in CHARCOAL else None)
            out.append(
                {
                    "year": year,
                    "category": TABLES[table][0],
                    "item": item,
                    "parent_item": parent if parent != item else None,
                    "is_subtotal": item == parent,
                    "subset": subset,
                    "area": a[0],
                    "area_name": a[1],
                    "production": None if quantity is None else round(quantity, 3),
                    "unit": unit_of(table, item, year),
                    "symbol": symbol,
                    "source_sha256": sha256,
                }
            )
    if (blanks := sum(row["symbol"] == BLANK for row in out)) > MAX_BLANKS:
        raise RuntimeError(f"特用林産物の {table} ({year}) に空欄が {blanks} 個ある")
    return out

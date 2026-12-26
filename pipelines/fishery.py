"""海面漁業生産統計調査・内水面漁業生産統計調査の都道府県別・魚種別の生産量 (統計表 Excel)。

農林水産省の「漁業・養殖業生産統計」(確報) から、海面漁業・海面養殖業・内水面漁業・内水面養殖業の
魚種別の量を、全国と都道府県について取る。4 つの部門を同じ形の行にそろえる。

- 2003 年以降: 年ごとの確報の 4 表 (海面漁業 2-2、海面養殖業 1、内水面漁業 1-1、内水面養殖業 2)
- 1956〜2002 年の海面漁業: 長期累年統計の「海面漁業魚種別漁獲量累年統計」(全国と 39 都道府県、
  沖縄県は 1962 年から)。2003 年以降の分も載るが、年ごとの確報を使う

大海区・北海道の振興局・県内の海区 (「青森（太平洋北区）」など) の行は取らない。
真珠は kg で公表されるのを t に直す (海面養殖業の計にも t で足されている)。

出典: 農林水産省 海面漁業生産統計調査
https://www.e-stat.go.jp/stat-search/files?toukei=00500216
"""

import logging
import re
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from pipelines import estat_files
from pipelines.estat_files import Tree, norm

logger = logging.getLogger("pipelines")

STATS_CODE = "00500216"
TSTAT = "000001015174"
# 確報の一覧の分類 (tclass1)
REPORT_CLASS = "000001015175"
PAGE_URL = f"https://www.e-stat.go.jp/stat-search/files?toukei={STATS_CODE}"
# N 年の確報は N+2 年の 2〜3 月に出る
LAG_YEARS = 2
FIRST_YEAR = 2003

TITLES = {
    "marine_catch": re.compile(r"海面漁業の部2-2大海区都道府県振興局別統計魚種別漁獲量(?!\(さけ)"),
    "marine_aquaculture": re.compile(r"都道府県別統計養殖魚種別収獲量\(種苗養殖を除く"),
    "inland_catch": re.compile(r"内水面漁業漁獲量.*都道府県別・魚種別漁獲量"),
    "inland_aquaculture": re.compile(r"内水面養殖業収獲量.*都道府県別・魚種別収獲量"),
}

MARINE_CATCH = Tree(
    {
        "合計": ["魚類", "えび類", "かに類", "おきあみ類", "貝類", "いか類", "たこ類", "うに類", "なまこ類",
                "海産ほ乳類", "その他の水産動物類", "海藻類"],
        "魚類": ["まぐろ類", "かじき類", "かつお類", "さめ類", "さけ・ます類", "このしろ", "にしん", "いわし類",
                "あじ類", "さば類", "さんま", "ぶり類", "ひらめ・かれい類", "たら類", "ほっけ", "めぬけ類", "きちじ",
                "はたはた", "にぎす類", "にべ・ぐち類", "えそ類", "いぼだい", "あなご類", "はも", "たちうお",
                "ほうぼう類", "かながしら類", "えい類", "たい類", "いさき", "さわら類", "しいら類", "とびうお類",
                "ぼら類", "すずき類", "いかなご", "あまだい類", "ふぐ類", "その他の魚類"],
        "まぐろ類": ["くろまぐろ", "みなみまぐろ", "びんなが", "めばち", "きはだ", "その他のまぐろ類"],
        "かじき類": ["まかじき", "めかじき", "くろかじき類", "その他のかじき類"],
        "かつお類": ["かつお", "そうだがつお類"],
        "さけ・ます類": ["さけ類", "ます類"],
        "いわし類": ["まいわし", "うるめいわし", "かたくちいわし", "しらす"],
        "あじ類": ["まあじ", "むろあじ類"],
        "ひらめ・かれい類": ["ひらめ", "かれい類"],
        "たら類": ["まだら", "すけとうだら"],
        "にべ・ぐち類": ["きぐち", "その他のにべ・ぐち類"],
        "たい類": ["まだい", "ちだい・きだい", "ちだい", "きだい", "くろだい・へだい", "くろだい", "へだい"],
        "えび類": ["いせえび", "くるまえび", "その他のえび類"],
        "かに類": ["たらばがに", "ずわいがに", "べにずわいがに", "がざみ類", "その他のかに類"],
        "貝類": ["あわび類", "さざえ", "はまぐり類", "あさり類", "ほたてがい", "うばがい(ほっき)", "さるぼう(もがい)",
                "その他の貝類"],
        "いか類": ["こういか類", "するめいか", "あかいか", "その他のいか類"],
        "海藻類": ["こんぶ類", "わかめ類", "ひじき", "てんぐさ類", "ふのり類", "その他の海藻類"],
    },
    aliases={
        "くろかじき類(くろかわ類)": "くろかじき類",
        "いかなご類": "いかなご",
        "その他のいか": "その他のいか類",
    },
    skip={"年次"},
)
MARINE_AQUACULTURE = Tree(
    {
        "合計": ["魚類", "貝類", "くるまえび", "ほや類", "その他の水産動物類", "海藻類", "真珠"],
        "魚類": ["ぎんざけ", "ぶり類", "まあじ", "しまあじ", "まだい", "ひらめ", "ふぐ類", "くろまぐろ", "その他の魚類"],
        "ぶり類": ["ぶり", "かんぱち", "その他のぶり類"],
        "貝類": ["ほたてがい", "かき類", "その他の貝類"],
        "海藻類": ["こんぶ類", "わかめ類", "のり類", "もずく類", "その他の海藻類"],
        "のり類": ["くろのり", "まぜのり", "あおのり", "ばらのり", "ばらのり(生重量)", "生のり類"],
        "真珠": ["大玉", "中玉", "小玉", "厘玉", "半円真珠"],
    },
    # かき類は殻付きの重さで計に入る。むき身は同じかきの換算値
    aliases={"かき類(殻付き)": "かき類"},
    skip={"かき類(むき身)"},
)
PEARL_SIZES = set(MARINE_AQUACULTURE.children["真珠"])
INLAND_FISH = [
    "さけ類", "からふとます", "さくらます", "陸封性さけ・ます類", "その他のさけ・ます類", "わかさぎ", "あゆ", "しらうお",
    "こい", "ふな", "うぐい", "おいかわ", "うぐい・おいかわ", "うなぎ", "どじょう", "ぼら類", "はぜ類", "その他の魚類",
]  # fmt: skip
# 2005 年までは藻類が別の列で、陸封性さけ・ます類を種ごとに分ける
INLAND_CATCH_2005 = Tree(
    {
        "合計": ["魚類", "貝類", "その他の水産動物類", "藻類"],
        "魚類": INLAND_FISH,
        "陸封性さけ・ます類": ["ひめます", "にじます", "やまめ", "いわな", "その他の陸封性さけ・ます類"],
        "貝類": ["しじみ"],
        "その他の水産動物類": ["えび類"],
    }
)
INLAND_CATCH = Tree(
    {
        "合計": ["魚類", "貝類", "その他の水産動植物類"],
        "魚類": INLAND_FISH,
        "貝類": ["しじみ", "その他の貝類"],
        "その他の水産動植物類": ["えび類", "えび類以外の水産動植物類"],
    },
    aliases={"その他のその他の水産動植物類": "えび類以外の水産動植物類"},
    skip={"天然産種苗採捕"},
)
INLAND_AQUACULTURE = Tree(
    {
        "合計": ["ます類", "あゆ", "こい", "うなぎ", "その他の魚類", "淡水真珠"],
        "ます類": ["にじます", "その他のます類"],
    },
    aliases={"その他の合計": "その他の魚類"},
    # 真珠母貝は計に入らない
    skip={"真珠母貝"},
)
SECTORS = {
    "marine_catch": "海面漁業",
    "marine_aquaculture": "海面養殖業",
    "inland_catch": "内水面漁業",
    "inland_aquaculture": "内水面養殖業",
}
# 見出しのセルが空のファイル。前後の年の並びと値の続き方から決めた
MISSING_LABELS = {
    ("marine_aquaculture", 2005): {"その他の貝類": ["くるまえび", "ほや類", "その他の水産動物類"]},
    ("inland_catch", 2005): {"さけ類": ["からふとます", "さくらます"]},
    # 天然産種苗採捕の計。漁獲量の内数なので取らない
    ("inland_catch", 2007): {"その他": ["天然産種苗採捕"]},
    ("inland_catch", 2009): {"さけ類": ["からふとます", "さくらます"]},
}
# 長期累年統計の原典の誤りで値が使えない所。かれい類の列だけ、茨城県と新潟県、千葉県と富山県、
# 東京都と石川県、神奈川県と福井県の値が入れ替わっていて、魚類の内訳の合計が両方の県で同じ量だけ逆にずれる
# (1966 年は石川県が 100,955t 多く、東京都が 100,955t 少ない)。1968 年からは合う
BROKEN_YEARS = range(1956, 1968)
BROKEN_AREAS = {"08000", "12000", "13000", "14000", "15000", "16000", "17000", "18000"}
BROKEN_ITEMS = {"かれい類", "ひらめ・かれい類"}
# kg で公表される品目。表の計には t で足されている
KG_ITEMS = {"真珠", "淡水真珠"}
SCHEMA = pa.schema(
    [
        ("sector", pa.string()),
        ("year", pa.int32()),
        ("species", pa.string()),
        ("parent_species", pa.string()),
        ("is_subtotal", pa.bool_()),
        ("area", pa.string()),
        ("area_name", pa.string()),
        ("quantity_t", pa.float64()),
        ("symbol", pa.string()),
        ("source_sha256", pa.string()),
    ]
)


def tree_of(name: str, year: int) -> Tree:
    return {
        "marine_catch": MARINE_CATCH,
        "marine_aquaculture": MARINE_AQUACULTURE,
        "inland_catch": INLAND_CATCH_2005 if year <= 2005 else INLAND_CATCH,
        "inland_aquaculture": INLAND_AQUACULTURE,
    }[name]


def parse_history(body: bytes, area_name: str) -> list[dict]:
    """長期累年統計 (1 ファイル = 1 地域、1 行 = 1 年) の 2002 年までを読む。"""
    rows = estat_files.sheet(body)
    region = estat_files.area([area_name])
    if region is None or not any(estat_files.area(row) == region for row in rows[:5]):
        raise RuntimeError(f"長期累年統計の地域が {area_name} でない")
    years = [re.search(r"\((\d{4})\)$", norm(row[0])) for row in rows]
    first = next(i for i, m in enumerate(years) if m)
    labels = estat_files.header_labels(rows, first)
    filled = [i for i, label in enumerate(labels) if label]
    names = MARINE_CATCH.resolve([labels[i] for i in filled])
    out = []
    for m, row in zip(years, rows, strict=True):
        if not m or int(m[1]) >= FIRST_YEAR:
            continue
        for i, name in zip(filled, names, strict=True):
            if name:
                quantity, symbol = estat_files.value(row[i])
                out.append(
                    {"year": int(m[1]), "area": region[0], "area_name": region[1], "item": name,
                     "quantity": quantity, "symbol": symbol}
                )  # fmt: skip
    return out


def is_broken(row: dict) -> bool:
    return row["year"] in BROKEN_YEARS and row["area"] in BROKEN_AREAS and row["item"] in BROKEN_ITEMS


def records(name: str, tree: Tree, rows: list[dict]) -> list[dict]:
    """1 部門の値を表の行にする。

    どの地域も「…」(調べていない) の魚種は、その年の表に無いものとして落とす。まとまりの親子は、
    その年の表にある魚種だけで決める (ぶり類の計が無い年は、ぶりの親を魚類にする)。
    """
    surveyed: dict[int, set[str]] = {}
    for row in rows:
        if row["symbol"] != "…":
            surveyed.setdefault(row["year"], set()).add(row["item"])
    parents = {
        year: {item: next((a for a in reversed(tree.ancestors(item)) if a in items), None) for item in items}
        for year, items in surveyed.items()
    }
    subtotals = {year: set(p.values()) for year, p in parents.items()}
    return [
        {
            "sector": SECTORS[name],
            "year": row["year"],
            "species": row["item"],
            "parent_species": parents[row["year"]][row["item"]],
            "is_subtotal": row["item"] in subtotals[row["year"]],
            "area": row["area"],
            "area_name": row["area_name"],
            "quantity_t": row["quantity"] / 1000
            if row["item"] in KG_ITEMS and row["quantity"] is not None
            else row["quantity"],
            "symbol": row["symbol"],
            "source_sha256": row["sha256"],
        }
        for row in rows
        if row["item"] in surveyed[row["year"]] and not is_broken(row)
    ]


def build_fishery(dest_dir: str) -> None:
    """統計表 Excel を取り、部門 × 年 × 魚種 × 地域の縦持ちの Parquet に書く。"""
    dest = Path(dest_dir)
    files = estat_files.yearly_files(SECTORS, STATS_CODE, TSTAT, REPORT_CLASS, TITLES, LAG_YEARS)
    history = estat_files.known_files("marine_catch_history")
    ids = [*history.values(), *(id_ for years in files.values() for id_ in years.values())]
    bodies = estat_files.download(dict.fromkeys(ids, PAGE_URL), dest, "fishery")

    rows = {
        name: [
            row | {"year": year, "sha256": bodies[id_][1]}
            for year, id_ in years.items()
            for row in estat_files.parse_areas(
                bodies[id_][0], tree_of(name, year), missing=MISSING_LABELS.get((name, year))
            )
            if row["item"] not in PEARL_SIZES
        ]
        for name, years in files.items()
    }
    rows["marine_catch"] += [
        row | {"sha256": bodies[id_][1]}
        for area_name, id_ in history.items()
        for row in parse_history(bodies[id_][0], area_name)
    ]
    out = [
        record
        for name, values in rows.items()
        for year_tree in ({id(t): t for t in (tree_of(name, FIRST_YEAR), tree_of(name, max(files[name])))}).values()
        for record in records(name, year_tree, [r for r in values if tree_of(name, r["year"]) is year_tree])
    ]
    pq.write_table(pa.Table.from_pylist(out, schema=SCHEMA), dest / "production.parquet")
    latest = {name: max(years) for name, years in files.items()}
    logger.info(f"  fishery: {len(out)} 行、最新 {latest}")

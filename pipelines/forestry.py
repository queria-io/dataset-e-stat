"""丸太の生産量 (木材統計調査) と、きのこ・山菜・木炭などの生産量 (特用林産物生産統計調査) の都道府県別の表 (統計表 Excel)。

- 木材統計調査の「主要部門別、樹種別素材生産量」。素材は、製材・合板・木材チップの原料にする丸太。
  合計・製材用・合板等用・木材チップ用が別のファイルで、これを 1 行の列にそろえる。2003 年から
- 特用林産基礎資料の「きのこ類の生産量」。2005 年から
- 特用林産基礎資料の、たけのこ・わさび・山菜・薬草・竹・桐・うるし・木炭。読み方は special_forest_products.py

素材生産量の 2003 年の表だけは、広葉樹を なら・ぶな・その他 に分ける。ほかの年は広葉樹の計だけなので、
2003 年も計だけを取る。

出典: 農林水産省 木材統計調査、林野庁 特用林産物生産統計調査
https://www.e-stat.go.jp/stat-search/files?toukei=00500217
https://www.e-stat.go.jp/stat-search/files?toukei=00501004
"""

import logging
import re
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from pipelines import estat_files, special_forest_products
from pipelines.estat_files import Tree

logger = logging.getLogger("pipelines")

ROUNDWOOD_CODE = "00500217"
ROUNDWOOD_TITLE = "主要部門別、樹種別素材生産量"
ROUNDWOOD = {
    "roundwood_total": ("production_m3", re.compile(ROUNDWOOD_TITLE + "合計")),
    "roundwood_sawnwood": ("sawnwood_m3", re.compile(ROUNDWOOD_TITLE + "製材用")),
    "roundwood_plywood": ("plywood_m3", re.compile(ROUNDWOOD_TITLE + "合板等?用")),
    "roundwood_wood_chips": ("wood_chips_m3", re.compile(ROUNDWOOD_TITLE + "木材チップ用")),
}
ROUNDWOOD_SPECIES = Tree(
    {
        "合計": ["針葉樹", "広葉樹"],
        "針葉樹": ["あかまつ・くろまつ", "すぎ", "ひのき", "からまつ", "えぞまつ・とどまつ", "その他の針葉樹"],
        "広葉樹": ["なら", "ぶな", "その他の広葉樹"],
    }
)
HARDWOODS = set(ROUNDWOOD_SPECIES.children["広葉樹"])

MUSHROOM_CODE = "00501004"
MUSHROOM_TITLE = re.compile(r"きのこ類の生産量(?!\(消費)")
DRIED = "(生換算値)"
# {品目: 親}。順番は表の列の順
MUSHROOMS = {
    "合計": None,
    "しいたけ": "合計",
    "乾しいたけ": "しいたけ",
    "生しいたけ": "しいたけ",
    "なめこ": "合計",
    "えのきたけ": "合計",
    "ひらたけ": "合計",
    "ぶなしめじ": "合計",
    "まいたけ": "合計",
    "エリンギ": "合計",
    "まつたけ": "合計",
    "きくらげ類": "合計",
    "乾きくらげ類": "きくらげ類",
    "生きくらげ類": "きくらげ類",
    "たもぎたけ": "合計",
    "その他のきのこ": "合計",
}
MUSHROOM_LABELS = {
    "きのこ類総計": "合計",
    "きのこ類合計": "合計",
    "総計": "合計",
    "しいたけ計": "しいたけ",
    "きくらげ": "きくらげ類",
    "その他計": "その他のきのこ",
}
SUBTOTAL_LABELS = {"計", "小計", "合計"}
SPLIT = ("しいたけ", "きくらげ類")

ROUNDWOOD_SCHEMA = pa.schema(
    [("year", pa.int32()), ("species", pa.string()), ("parent_species", pa.string()), ("is_subtotal", pa.bool_()),
     ("area", pa.string()), ("area_name", pa.string())]
    + [(column, pa.float64()) for column, _ in ROUNDWOOD.values()]
    + [(f"{column}_symbol", pa.string()) for column, _ in ROUNDWOOD.values()]
    + [("source_sha256", pa.string())]
)  # fmt: skip
MUSHROOM_SCHEMA = pa.schema(
    [("year", pa.int32()), ("item", pa.string()), ("parent_item", pa.string()), ("is_subtotal", pa.bool_()),
     ("area", pa.string()), ("area_name", pa.string()), ("production_t", pa.float64()),
     ("dry_weight_t", pa.float64()), ("symbol", pa.string()), ("source_sha256", pa.string())]
)  # fmt: skip
FOREST_PRODUCT_TITLES = {"mushroom": MUSHROOM_TITLE} | {
    name: title for name, (_, title) in special_forest_products.TABLES.items()
}
PAGE_URL = "https://www.e-stat.go.jp/stat-search/files?toukei={}"
SPECIAL_SCHEMA = pa.schema(
    [("year", pa.int32()), ("category", pa.string()), ("item", pa.string()), ("parent_item", pa.string()),
     ("is_subtotal", pa.bool_()), ("subset", pa.string()), ("area", pa.string()), ("area_name", pa.string()),
     ("production", pa.float64()), ("unit", pa.string()), ("symbol", pa.string()), ("source_sha256", pa.string())]
)  # fmt: skip
# 木材統計調査の確報は調査年の翌年末、特用林産物は翌年の 8〜9 月に出る
ROUNDWOOD_LAG_YEARS = 3
MUSHROOM_LAG_YEARS = 2


def roundwood_rows(years: dict[str, dict[int, str]], bodies: dict[str, tuple[bytes, str]]) -> list[dict]:
    """用途別の 4 つのファイルを、年 × 樹種 × 地域の 1 行にそろえる。単位は千 m3 から m3 に直す。"""
    out: dict[tuple, dict] = {}
    for name, (column, _) in ROUNDWOOD.items():
        for year, id_ in years[name].items():
            body, sha256 = bodies[id_]
            for row in estat_files.parse_areas(body, ROUNDWOOD_SPECIES):
                if (species := row["item"]) in HARDWOODS:
                    continue
                record = out.setdefault(
                    (year, species, row["area"]),
                    {
                        "year": year,
                        "species": species,
                        "parent_species": ROUNDWOOD_SPECIES.parent.get(species),
                        "is_subtotal": species in ("合計", "針葉樹"),
                        "area": row["area"],
                        "area_name": row["area_name"],
                    },
                )
                record[column] = None if row["quantity"] is None else row["quantity"] * 1000
                record[f"{column}_symbol"] = row["symbol"]
                # 出典のファイルは合計の表で代表する
                if name == "roundwood_total":
                    record["source_sha256"] = sha256
    return list(out.values())


def mushroom_items(labels: list[str]) -> list[str | None]:
    """列の見出しを品目名にする。取らない列は None。

    しいたけ・きくらげ類の「計」は、年によって内訳の左にも右にもある。内訳の列の隣にある「計」を
    その品目の計とする。残りの「計」「合計」は食料需給表の対象になる品目の小計で、総計から
    たもぎたけ と その他 を引いた値なので取らない。
    """
    parts = [next((g for g in SPLIT if MUSHROOMS.get(label.removesuffix(DRIED)) == g), None) for label in labels]
    out: list[str | None] = []
    for i, label in enumerate(labels):
        name = MUSHROOM_LABELS.get(label, label)
        if label in SUBTOTAL_LABELS:
            left = parts[i - 1] if i else None
            right = parts[i + 1] if i + 1 < len(labels) else None
            out.append(left or right)
        elif name.removesuffix(DRIED) in MUSHROOMS:
            out.append(name)
        elif estat_files.REGION_LABEL.match(label):
            out.append(None)
        else:
            raise RuntimeError(f"知らないきのこの見出し: {label!r}")
    if repeated := {n for n in out if n and out.count(n) > 1}:
        raise RuntimeError(f"同じ品目の列が 2 つある: {sorted(repeated)}")
    if missing := {"合計", "しいたけ", "生しいたけ", "きくらげ類"} - set(out):
        raise RuntimeError(f"きのこの列が無い: {sorted(missing)}")
    return out


def mushroom_rows(year: int, body: bytes, sha256: str) -> list[dict]:
    """1 年分のきのこの表。乾しいたけ・乾きくらげ類は、生に換算した重さと乾燥した重さを別の列にする。"""
    # 2019 年までは、全国の行の見出しが「合計」
    cells = estat_files.parse_table(body, mushroom_items, total_row="合計")
    items = {row["item"] for row in cells}
    dried = {(row["area"], row["item"]): row for row in cells if row["item"] + DRIED in items}
    return [
        {
            "year": year,
            "item": item,
            "parent_item": MUSHROOMS[item],
            "is_subtotal": item in MUSHROOMS.values(),
            "area": row["area"],
            "area_name": row["area_name"],
            "production_t": rounded(row["quantity"]),
            "dry_weight_t": rounded(dried[row["area"], item]["quantity"]) if row["item"].endswith(DRIED) else None,
            "symbol": row["symbol"],
            "source_sha256": sha256,
        }
        for row in cells
        if (row["area"], row["item"]) not in dried
        for item in [row["item"].removesuffix(DRIED)]
    ]


def rounded(quantity: float | None) -> float | None:
    """Excel の計算で付いた浮動小数の誤差 (99787.19999…) を落とす。公表値は小数 2 桁まで。"""
    return None if quantity is None else round(quantity, 3)


def build_forestry(dest_dir: str | Path) -> None:
    dest = Path(dest_dir)
    dest.mkdir(parents=True, exist_ok=True)
    years = estat_files.yearly_files(
        ROUNDWOOD, ROUNDWOOD_CODE, "000001014476", "000001014477",
        {name: title for name, (_, title) in ROUNDWOOD.items()}, ROUNDWOOD_LAG_YEARS,
    ) | estat_files.yearly_files(
        FOREST_PRODUCT_TITLES, MUSHROOM_CODE, "000001021191", "000001021192", FOREST_PRODUCT_TITLES, MUSHROOM_LAG_YEARS
    )  # fmt: skip
    pages = {id_: PAGE_URL.format(ROUNDWOOD_CODE if name in ROUNDWOOD else MUSHROOM_CODE)
             for name, ids in years.items() for id_ in ids.values()}  # fmt: skip
    bodies = estat_files.download(pages, dest, "forestry")
    roundwood = roundwood_rows(years, bodies)
    mushroom = [row for year, id_ in years["mushroom"].items() for row in mushroom_rows(year, *bodies[id_])]
    special = [
        row
        for name in special_forest_products.TABLES
        for year, id_ in years[name].items()
        for row in special_forest_products.parse(name, year, *bodies[id_])
    ]
    pq.write_table(pa.Table.from_pylist(roundwood, schema=ROUNDWOOD_SCHEMA), dest / "roundwood.parquet")
    pq.write_table(pa.Table.from_pylist(mushroom, schema=MUSHROOM_SCHEMA), dest / "mushroom.parquet")
    pq.write_table(pa.Table.from_pylist(special, schema=SPECIAL_SCHEMA), dest / "special_product.parquet")
    logger.info(
        f"  forestry: 丸太 {len(roundwood)} 行 (最新 {max(years['roundwood_total'])} 年)、"
        f"きのこ {len(mushroom)} 行 (最新 {max(years['mushroom'])} 年)、"
        f"ほかの特用林産物 {len(special)} 行"
    )

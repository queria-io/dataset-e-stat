"""全国がん登録 罹患数・率 都道府県一覧の「22-A 年齢階級別罹患数：都道府県別、性別」(統計表 Excel)。

部位ごとに 1 ファイル、年ごとに 26 ファイル。2016 年 (全国がん登録の開始) から。統計表データベース (API) には無い。
ファイルの ID は e-Stat のファイル一覧から毎回探す。上皮内がんを含む 22-B は収録しない。

1 行が 性別 × 地域、1 列が年齢階級。最初の行が見出しで、2 行目からすぐ値が始まる。
地域は 全国・47 都道府県・外国・不詳。性別は 男・女・総数で、総数は性別不詳を含むので男女の和より大きいことがある。
子宮・卵巣は女と総数、前立腺は男と総数だけが載る。
"""

import io
import logging
import re
from pathlib import Path

import openpyxl
import pyarrow as pa
import pyarrow.parquet as pq

from pipelines import check_latest_year, estat_files
from pipelines.estat_files import norm

logger = logging.getLogger("pipelines")

STATS_CODE = "00450173"
LIST_PARAMS = (
    f"toukei={STATS_CODE}&tstat=000001133323&cycle=7"
    "&tclass1=000001133363&tclass2=000001133368&tclass3=000001133370&tclass4val=0"
)
PAGE_URL = f"https://www.e-stat.go.jp/stat-search/files?toukei={STATS_CODE}"
TITLE = re.compile(r"22-A-(\d+)")
FIRST_YEAR = 2016
# 調査年 N の罹患数は N+3 年の 1〜3 月に出る
LAG_YEARS = 3

# {表番号: (ICD-10, 部位)}
SITES = {
    1: ("C00-C96", "全部位"),
    2: ("C00-C14", "口腔・咽頭"),
    3: ("C15", "食道"),
    4: ("C16", "胃"),
    5: ("C18-C20", "大腸"),
    6: ("C18", "結腸"),
    7: ("C19-C20", "直腸"),
    8: ("C22", "肝および肝内胆管"),
    9: ("C23-C24", "胆のう・胆管"),
    10: ("C25", "膵臓"),
    11: ("C32", "喉頭"),
    12: ("C33-C34", "肺"),
    13: ("C43-C44", "皮膚"),
    14: ("C50", "乳房"),
    15: ("C53-C55", "子宮"),
    16: ("C53", "子宮頸部"),
    17: ("C54", "子宮体部"),
    18: ("C56", "卵巣"),
    19: ("C61", "前立腺"),
    20: ("C67", "膀胱"),
    21: ("C64-C66 C68", "腎・尿路"),
    22: ("C70-C72", "脳・中枢神経系"),
    23: ("C73", "甲状腺"),
    24: ("C81-C85 C96", "悪性リンパ腫"),
    25: ("C88-C90", "多発性骨髄腫"),
    26: ("C91-C95", "白血病"),
}
SEX = {"男": "male", "女": "female", "総数": "total"}
FEMALE_ONLY, MALE_ONLY = {15, 16, 17, 18}, {19}
# 住所が都道府県に決まらない行。地域コードは無い
NO_PREFECTURE = {"外国", "不詳"}

SCHEMA = pa.schema(
    [("year", pa.int32()), ("site_code", pa.string()), ("site", pa.string()), ("sex", pa.string()),
     ("area", pa.string()), ("area_name", pa.string()), ("age_class", pa.string()),
     ("new_cases", pa.int64()), ("source_sha256", pa.string())]
)  # fmt: skip


def files() -> dict[tuple[int, int], str]:
    """{(調査年, 表番号): 統計表 ID}。年の抜けと、26 部位がそろわない年があれば止める。"""
    out: dict[tuple[int, int], str] = {}
    for year, title, id_ in estat_files.class_files(LIST_PARAMS):
        if not (hit := TITLE.search(title)):
            continue
        table = int(hit[1])
        if table not in SITES or norm(SITES[table][0]) not in title:
            raise RuntimeError(f"全国がん登録 {year} 年の 22-A-{table} の部位が想定と違う: {title[:200]}")
        if out.setdefault((year, table), id_) != id_:
            raise RuntimeError(f"全国がん登録 {year} 年の 22-A-{table} に当たるファイルが複数ある")
    latest = max((year for year, _ in out), default=0)
    if missing := {(y, t) for y in range(FIRST_YEAR, latest + 1) for t in SITES} - out.keys():
        raise RuntimeError(f"全国がん登録に無い表がある: {sorted(missing)[:5]}")
    check_latest_year(latest, LAG_YEARS)
    return out


def parse(year: int, table: int, body: bytes, sha256: str) -> list[dict]:
    """1 ファイルを、性別 × 地域 × 年齢階級の 1 値 1 行にする。合計の列は、年齢階級の和と比べて捨てる。"""
    # ファイルに書かれた表の範囲が 1 行目だけなので、範囲を信じる読み取り専用モード (estat_files.sheet) では読めない
    header, *rows = openpyxl.load_workbook(io.BytesIO(body), data_only=True).worksheets[0].iter_rows(values_only=True)
    labels = [norm(c) for c in header]
    if (
        labels[0] not in ("id", f"{year}年")
        or labels[1:4] != ["性別", "都道府県", "総数"]
        or labels[4] != "0-4歳"
        or labels[-1] != "不詳"
    ):
        raise RuntimeError(f"全国がん登録 {year} 年の 22-A-{table} の見出しが想定と違う: {labels}")
    code, site = SITES[table]
    out, seen = [], set()
    for row in rows:
        if norm(row[1]) not in SEX:
            continue
        name = norm(row[2])
        area = (None, name) if name in NO_PREFECTURE else estat_files.area([row[2]])
        if area is None:
            raise RuntimeError(f"全国がん登録 {year} 年の 22-A-{table} に知らない地域: {name}")
        if (norm(row[1]), name) in seen:
            raise RuntimeError(f"全国がん登録 {year} 年の 22-A-{table} の {row[1]} {name} が 2 行ある")
        seen.add((norm(row[1]), name))
        total, *values = (count(cell) for cell in row[3:])
        if total != sum(values):
            raise RuntimeError(f"全国がん登録 {year} 年の 22-A-{table} の {row[1]} {name} で年齢階級の和が総数と違う")
        out += [
            {
                "year": year, "site_code": code, "site": site, "sex": SEX[norm(row[1])],
                "area": area[0], "area_name": area[1], "age_class": label, "new_cases": value, "source_sha256": sha256,
            }
            for label, value in zip(labels[4:], values, strict=True)
        ]  # fmt: skip
    sexes = {"女", "総数"} if table in FEMALE_ONLY else {"男", "総数"} if table in MALE_ONLY else set(SEX)
    if {sex for sex, _ in seen} != sexes or len(seen) != 50 * len(sexes):
        raise RuntimeError(
            f"全国がん登録 {year} 年の 22-A-{table} に全国・47都道府県・外国・不詳がそろわない: {len(seen)}"
        )
    return out


def count(cell) -> int:
    number, symbol = estat_files.value(cell)
    if symbol not in (None, "-") or (number or 0) % 1:
        raise RuntimeError(f"罹患数が読めない: {cell!r}")
    return int(number or 0)


def build_cancer_registry(dest_dir: str | Path) -> None:
    dest = Path(dest_dir)
    dest.mkdir(parents=True, exist_ok=True)
    ids = files()
    bodies = estat_files.download(dict.fromkeys(ids.values(), PAGE_URL), dest, "cancer_registry")
    rows = [row for (year, table), id_ in sorted(ids.items()) for row in parse(year, table, *bodies[id_])]
    pq.write_table(pa.Table.from_pylist(rows, schema=SCHEMA), dest / "incidence.parquet")
    logger.info(f"  cancer_registry: {len(rows)} 行 (最新 {max(year for year, _ in ids)} 年)")

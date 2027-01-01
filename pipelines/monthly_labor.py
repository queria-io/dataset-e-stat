"""毎月勤労統計調査（全国調査）の長期時系列表「実数・指数累積データ」(getDataCatalog + CSV)。

厚生労働省の毎月勤労統計調査のうち、全国の賃金・労働時間・雇用を、産業・事業所規模・就業形態別に月次で取る。
実数は1960年1月から、指数と前年同月比は1952年1月から。

■ 取り込み方

e-Stat のデータベースの表は 2015 年で更新が止まっていて、新しい月は統計表ファイルで配られる。
「長期時系列表」に全期間を 1 ファイルにまとめた CSV があり、毎月の確報で差し替わる (指数は基準年の
変更や労働者数の更新で過去の月も改訂される)。2 ファイルで約 38MB なので、毎日の Sync で取り直して置き換える。

同じ名前の CSV が「（参考）令和３年12月以前に公表した結果等」の下にもあるので、区分の名前で選ぶ。

■ ファイルの形

CP932 の CSV で、1 行が 年 × 月 × 産業 × 規模 × 就業形態。月が CY の行は暦年の平均なので取り込まない。
指数のファイルは、種別の列で指数の行と前年同月比の行に分かれている。横に並べて 1 行にする。

コードの意味は、同じ表を登録した e-Stat のデータベース (0003140393) のメタ情報と、表章産業一覧表による。
https://www.mhlw.go.jp/toukei/itiran/roudou/monthly/dl/maikin-hyousyou.pdf

出典: 厚生労働省 毎月勤労統計調査（全国調査）
https://www.e-stat.go.jp/stat-search/files?toukei=00450071
"""

import io
import json
import logging
import urllib.parse
from datetime import date
from pathlib import Path

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.csv as pacsv
import pyarrow.parquet as pq

from pipelines import EstatStatus, source_file
from shared.fetch import fetch, replacing

logger = logging.getLogger("pipelines")

CATALOG_URL = "https://api.e-stat.go.jp/rest/3.0/app/json/getDataCatalog"
STATS_CODE = "00450071"
SEARCH_WORD = "実数・指数累積データ"
CATEGORY = ("毎月勤労統計調査　全国調査", "長期時系列表", "実数・指数累積データ")
PAGE_LIMIT = 100
# 確報は翌々月の下旬に出る。1 月分だけは 4 月上旬になるので、4 月の初めは 4 か月前が最新になる
MAX_LAG_MONTHS = 4

KEYS = ["種別", "年", "月", "産業分類", "規模", "就業形態"]
ANNUAL_AVERAGE = "CY"
INDEX_ROW = "指数"
CHANGE_ROW = "伸び率、日数差、ポイント差"

# 表 → (CSV の名前, 最初の月, 種別の値)
TABLES = {
    "earnings_and_hours": ("実数・指数累積データ　実数", (1960, 1), {"実数"}),
    "indexes": ("実数・指数累積データ　指数・伸び率", (1952, 1), {INDEX_ROW, CHANGE_ROW}),
}

# CSV の見出し → 列名。並びも原典のとおりでなければ止める
MEASURES = {
    "earnings_and_hours": {
        "現金給与総額": "total_cash_earnings",
        "きまって支給する給与": "contractual_cash_earnings",
        "所定内給与": "scheduled_cash_earnings",
        "所定外給与": "non_scheduled_cash_earnings",
        "特別給与": "special_cash_earnings",
        "総実労働時間": "total_hours_worked",
        "所定内労働時間": "scheduled_hours_worked",
        "所定外労働時間": "non_scheduled_hours_worked",
        "出勤日数": "days_worked",
        "前月末労働者数": "employees_at_previous_month_end",
        "増加労働者数": "employees_added",
        "減少労働者数": "employees_removed",
        "本月末労働者数": "employees_at_month_end",
        "パートタイム労働者数": "part_time_employees_at_month_end",
    },
    "indexes": {
        "現金給与総額": "total_cash_earnings",
        "きまって支給する給与": "contractual_cash_earnings",
        "所定内給与": "scheduled_cash_earnings",
        "所定外給与": "non_scheduled_cash_earnings",
        "特別給与": "special_cash_earnings",
        "実質賃金指数（現金給与総額）": "real_total_cash_earnings",
        "実質賃金指数（きまって支給する給与）": "real_contractual_cash_earnings",
        "総実労働時間": "total_hours_worked",
        "所定内労働時間": "scheduled_hours_worked",
        "所定外労働時間": "non_scheduled_hours_worked",
        "出勤日数": "days_worked",
        "常用雇用": "regular_employment",
        "パートタイム労働者比率": "part_time_ratio",
        "入職率": "accession_rate",
        "離職率": "separation_rate",
    },
}

ESTABLISHMENT_SIZES = {
    "T": "5人以上",
    "0": "30人以上",
    "4": "500人以上",
    "5": "100～499人",
    "7": "30～99人",
    "9": "5～29人",
}
EMPLOYMENT_TYPES = {"0": "就業形態計", "1": "一般労働者", "2": "パートタイム労働者"}

# 中分類をまとめた計。大分類の中の区分なので、大分類とも中分類とも重なる
SUBTOTALS = {
    "E-1": "消費関連製造業",
    "E-2": "素材関連製造業",
    "E-3": "機械関連製造業",
    "I-1": "卸売業",
    "I-2": "小売業",
}
INDUSTRIES = {
    "TL": "調査産業計",
    "C": "鉱業，採石業，砂利採取業",
    "D": "建設業",
    "D06": "総合工事業",
    "D07": "職別工事業(設備工事業を除く)",
    "D08": "設備工事業",
    "E": "製造業",
    "E09": "食料品製造業、飲料・たばこ・飼料製造業",
    "E11": "繊維工業",
    "E12": "木材・木製品製造業（家具を除く）",
    "E13": "家具・装備品製造業",
    "E14": "パルプ・紙・紙加工品製造業",
    "E15": "印刷・同関連業",
    "E16": "化学工業、石油製品・石炭製品製造業",
    "E18": "プラスチック製品製造業（別掲を除く）",
    "E19": "ゴム製品製造業",
    "E21": "窯業・土石製品製造業",
    "E22": "鉄鋼業",
    "E23": "非鉄金属製造業",
    "E24": "金属製品製造業",
    "E25": "はん用機械器具製造業",
    "E26": "生産用機械器具製造業",
    "E27": "業務用機械器具製造業",
    "E28": "電子部品・デバイス・電子回路製造業",
    "E29": "電気機械器具製造業",
    "E30": "情報通信機械器具製造業",
    "E31": "輸送用機械器具製造業",
    "E32": "その他の製造業、なめし革・同製品・毛皮製造業",
    "F": "電気・ガス・熱供給・水道業",
    "F33": "電気業",
    "G": "情報通信業",
    "G37": "通信業",
    "G39": "情報サービス業",
    "G41": "映像・音声・文字情報制作業",
    "H": "運輸業，郵便業",
    "H42": "鉄道業",
    "H43": "道路旅客運送業",
    "H44": "道路貨物運送業",
    "I": "卸売業，小売業",
    "I51": "繊維・衣服等卸売業",
    "I52": "飲食料品卸売業",
    "I54": "機械器具卸売業",
    "I56": "各種商品小売業",
    "I57": "織物・衣服・身の回り品小売業",
    "I58": "飲食料品小売業",
    "I59": "機械器具小売業",
    "J": "金融業，保険業",
    "J62": "銀行業",
    "J63": "協同組織金融業",
    "J64": "貸金業，クレジットカード業等非預金信用機関",
    "J65": "金融商品取引業，商品先物取引業",
    "J67": "保険業（保険媒介代理業，保険サービス業を含む）",
    "K": "不動産業，物品賃貸業",
    "K68": "不動産取引業、不動産賃貸業・管理業",
    "K70": "物品賃貸業",
    "L": "学術研究，専門・技術サービス業",
    "L71": "学術・開発研究機関",
    "L72": "専門サービス業（他に分類されないもの）",
    "L73": "広告業",
    "L74": "技術サービス業（他に分類されないもの）",
    "M": "宿泊業，飲食サービス業",
    "M75": "宿泊業",
    "M76": "飲食店",
    "M77": "持ち帰り・配達飲食サービス業",
    "N": "生活関連サービス業，娯楽業",
    "N80": "娯楽業",
    "O": "教育，学習支援業",
    "O81": "学校教育",
    "O82": "その他の教育，学習支援業",
    "P": "医療，福祉",
    "P83": "医療業",
    "P85": "社会保険・社会福祉・介護事業",
    "Q": "複合サービス事業",
    "Q87": "協同組合（他に分類されないもの）",
    "R": "サービス業（他に分類されないもの）",
    "R88": "廃棄物処理業",
    "R89": "自動車整備業、機械等修理業（別掲を除く）",
    "R91": "職業紹介・労働者派遣業",
    "R92": "その他の事業サービス業",
    **SUBTOTALS,
}


def industry_level(code: str) -> str:
    if code == "TL":
        return "total"
    if code in SUBTOTALS:
        return "subtotal"
    return "section" if len(code) == 1 else "division"


def file_urls(app_id: str) -> dict[str, tuple[str, str | None]]:
    """表ごとに、いちばん新しい調査年月の CSV の URL と掲載ページの URL を返す。"""
    found: dict[str, list[tuple[str, str, str | None]]] = {key: [] for key in TABLES}
    start_position = 1
    while True:
        params = {
            "appId": app_id,
            "statsCode": STATS_CODE,
            "searchWord": SEARCH_WORD,
            "limit": PAGE_LIMIT,
            "startPosition": start_position,
        }
        root = json.loads(fetch(f"{CATALOG_URL}?{urllib.parse.urlencode(params)}", user_agent=source_file.USER_AGENT))[
            "GET_DATA_CATALOG"
        ]
        if root["RESULT"]["STATUS"] not in (EstatStatus.OK, EstatStatus.PARTIAL):
            raise RuntimeError(f"getDataCatalog: API error: {root['RESULT'].get('ERROR_MSG', '')}")
        listing = root["DATA_CATALOG_LIST_INF"]
        items = listing.get("DATA_CATALOG_INF", [])
        for item in [items] if isinstance(items, dict) else items:
            title = item["DATASET"]["TITLE"]
            category = tuple(
                title.get(k) for k in ("TABULATION_CATEGORY", "TABULATION_SUB_CATEGORY1", "TABULATION_SUB_CATEGORY2")
            )
            if category != CATEGORY:
                continue
            resources = item["RESOURCES"]["RESOURCE"]
            for r in [resources] if isinstance(resources, dict) else resources:
                for key, (name, _, _) in TABLES.items():
                    if r["TITLE"].get("TABLE_NAME") == name and r["FORMAT"] == "CSV":
                        found[key].append((str(title["SURVEY_DATE"]), r["URL"], item["DATASET"].get("LANDING_PAGE")))
        next_key = listing.get("RESULT_INF", {}).get("NEXT_KEY")
        if not next_key:
            break
        if int(next_key) <= start_position:
            raise RuntimeError(f"getDataCatalog: NEXT_KEY {next_key} が startPosition {start_position} から進まない")
        start_position = int(next_key)
    missing = [TABLES[key][0] for key, urls in found.items() if not urls]
    if missing:
        raise RuntimeError(f"毎月勤労統計調査の長期時系列表に CSV が見つからない: {missing}")
    return {key: max(urls, key=lambda u: (u[0], u[1]))[1:] for key, urls in found.items()}


def _names(codes: pa.ChunkedArray, names: dict[str, str], what: str) -> pa.Array:
    values = codes.to_pylist()
    if unknown := set(values) - names.keys():
        raise RuntimeError(f"{what}に知らないコードがある: {sorted(unknown)}")
    return pa.array([names[v] for v in values], pa.string())


def read_csv(body: bytes, key: str) -> pa.Table:
    """CSV を読み、月の行だけを、コードに名前を付けて返す。row_type は種別の列。"""
    measures = MEASURES[key]
    table = pacsv.read_csv(
        io.BytesIO(body),
        read_options=pacsv.ReadOptions(encoding="cp932"),
        convert_options=pacsv.ConvertOptions(
            column_types={**{k: pa.string() for k in KEYS}, **{m: pa.float64() for m in measures}},
            null_values=[""],
            strings_can_be_null=False,
        ),
    )
    if table.column_names != KEYS + list(measures):
        raise RuntimeError(f"{key}: 見出しが想定と違う: {table.column_names}")
    table = table.filter(pc.not_equal(table["月"], ANNUAL_AVERAGE))
    row_types = set(table["種別"].unique().to_pylist())
    if row_types != TABLES[key][2]:
        raise RuntimeError(f"{key}: 種別が想定と違う: {sorted(row_types)}")
    industry_codes = pc.utf8_trim_whitespace(table["産業分類"])
    columns = {
        "row_type": table["種別"],
        "year": table["年"].cast(pa.int16()),
        "month": table["月"].cast(pa.int8()),
        "industry_code": industry_codes,
        "industry": _names(industry_codes, INDUSTRIES, "産業分類"),
        "industry_level": pa.array([industry_level(c) for c in industry_codes.to_pylist()], pa.string()),
        "establishment_size_code": table["規模"],
        "establishment_size": _names(table["規模"], ESTABLISHMENT_SIZES, "規模"),
        "employment_type_code": table["就業形態"],
        "employment_type": _names(table["就業形態"], EMPLOYMENT_TYPES, "就業形態"),
    }
    return pa.table({**columns, **{column: table[m] for m, column in measures.items()}})


def check_months(table: pa.Table, key: str, today: date) -> None:
    """最初の月から月の抜けが無く、最新の月が公表の予定より遅れていないことを確かめる。"""
    months = {y * 12 + m - 1 for y, m in zip(table["year"].to_pylist(), table["month"].to_pylist())}
    first_year, first_month = TABLES[key][1]
    first, last = first_year * 12 + first_month - 1, max(months)
    if min(months) != first or len(months) != last - first + 1:
        raise RuntimeError(f"{key}: {first_year}年{first_month}月から続いていない月がある")
    lag = today.year * 12 + today.month - 1 - last
    if lag > MAX_LAG_MONTHS:
        raise RuntimeError(f"{key}: 最新の月が {last // 12}年{last % 12 + 1}月で {lag} か月遅れている")


def build_monthly_labor(dest_dir: str, app_id: str) -> None:
    """実数と、指数・前年同月比の CSV を取り、Parquet に書く。"""
    dest = Path(dest_dir)
    (dest / "files").mkdir(parents=True, exist_ok=True)
    previous = source_file.previous_rows("monthly_labor")
    fetched = []
    for key, (url, page_url) in file_urls(app_id).items():
        path = dest / "files" / key
        row = source_file.fetch(url, path, previous, page_url)
        table = read_csv(path.read_bytes(), key)
        check_months(table, key, date.today())
        table = table.append_column("source_sha256", pa.array([row["sha256"]] * table.num_rows, pa.string()))
        with replacing(dest / f"{key}.parquet") as partial:
            pq.write_table(table, partial)
        fetched.append(row)
        logger.info(f"  monthly_labor {key}: {table.num_rows} 行")
    source_file.write(dest / "source_file.parquet", fetched, previous)

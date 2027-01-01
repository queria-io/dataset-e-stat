"""e-Stat データパイプライン。

1. census_boundary:    国勢調査境界データ取得 (Shapefile DL)
2. mesh_boundary:      1kmメッシュ境界データ取得 (統計GIS GML DL)
3. industry_code:      日本標準産業分類取得 (e-Stat 統計分類 CSV DL)
   classification_code: 職業・商品・ICD-10 などの統計分類取得 (同上)
4. stats_list:         統計表カタログ取得 (getStatsList)
5. meta_info:          メタ情報取得 (getMetaInfo) — 直近更新分のみ
6. ssds:               社会・人口統計体系データ取得 (getStatsData)
7. census_small_area:  国勢調査小地域(町丁・字等)統計取得 (searchKind=2 + getStatsData)、更新された表だけ
   census_small_area_2025: 令和7年国勢調査の小地域集計の CSV 取得 (e-Stat のファイル一覧)、更新された都道府県だけ
8. mesh_stats:         1kmメッシュ統計取得 (searchKind=2 + getStatsData)、更新された表だけ
9. census_municipality: 国勢調査 市区町村・都道府県別 基本集計取得 (getStatsData)
10. resident_registry: 住民基本台帳 人口・世帯数・人口動態・年齢階級別人口取得 (getDataCatalog + Excel DL)
11. economic_census:   経済センサス‐活動調査 産業横断的集計取得 (getStatsData)
12. census_commuting:  国勢調査 従業地・通学地集計取得 (getStatsData)
13. manufacture:       工業統計調査 市区町村別・産業中分類別統計取得 (getStatsData)
14. local_finance:     地方財政状況調査 決算収支・財政力取得 (getDataCatalog + CSV DL)
15. welfare_facility:  社会福祉施設等調査 施設数・定員・在所者数・従事者数取得 (getDataCatalog + CSV DL)
16. kaigo_service:     介護サービス施設・事業所調査 介護保険施設数・定員・事業所数取得 (getDataCatalog + CSV DL)
17. wage_structure:    賃金構造基本統計調査 都道府県別・産業別の賃金取得 (getDataCatalog + Excel DL)
18. school:            学校基本調査 小学校・中学校の学年別児童生徒数取得 (getDataCatalog + Excel DL)
19. school_health:     学校保健統計調査 都道府県別の身長・体重取得 (getDataCatalog + Excel DL)
20. crop:              作物統計調査 野菜の都道府県別の収穫量・出荷量取得 (getStatsList + getStatsData)
21. construction_orders: 建設工事受注動態統計調査 公共工事の発注機関別・施工都道府県別請負契約額取得 (getDataCatalog + Excel DL)
22. trade:             普通貿易統計 品別国別表の新しい年の分を取得 (getDataCatalog + CSV DL)
23. commerce:          商業動態統計調査 業種別商業販売額の時系列を取得 (getDataCatalog + Excel DL)
24. production:        経済産業省生産動態統計 月報の統計表を取得 (getDataCatalog + Excel DL)
25. job_placement:     一般職業紹介状況 都道府県別の求人数・求職者数・求人倍率を取得 (getDataCatalog + Excel DL)
26. traffic_accident: 交通事故統計月報 都道府県別の月中の発生件数・死者数・負傷者数 (getDataCatalog + CSV DL)
27. accommodation:    宿泊旅行統計調査 第2表の都道府県別延べ宿泊者数 (観光庁の Excel)
28. fishery:           漁業・養殖業生産統計 魚種別の漁獲量・収獲量 (e-Stat のファイル一覧 + Excel DL)
29. forestry:          木材統計調査の素材生産量と特用林産物生産統計調査のきのこ・山菜・木炭などの生産量 (同上)
30. cancer_registry:   全国がん登録 都道府県別・年齢階級別の罹患数 (e-Stat のファイル一覧 + Excel DL)
31. monthly_labor:     毎月勤労統計調査 産業別の賃金・労働時間・雇用の時系列 (getDataCatalog + CSV DL)
32. release_schedule:  政府統計の公表予定 (e-Stat の公表予定一覧)
33. dbt:               dbt ビルド

250mメッシュ統計はここでは取り込まない。量が多く CI のメモリに収まらないので、
手元で load_local_mesh.py を回してロードする (README「手元でだけ取り込むテーブル」)。
"""

import logging
import os
from datetime import date
from pathlib import Path

import yaml
from dbt.cli.main import dbtRunner

from pipelines import create_pipeline, prune_pipeline_state
from pipelines.accommodation import build_accommodation
from pipelines.cancer_registry import build_cancer_registry
from pipelines.census_boundary import download_boundary
from pipelines.census_commuting import (
    COMMUTING_TABLES,
    create_commuting_source,
)
from pipelines.census_municipality import (
    MUNICIPALITY_TABLES,
    create_municipality_source,
    fetch_municipality_ids,
)
from pipelines.census_small_area import load_small_area
from pipelines.census_small_area_2025 import load_small_area_2025
from pipelines.classification_code import build_classification_code
from pipelines.commerce import build_commerce_sales
from pipelines.construction_orders import build_construction_orders
from pipelines.crop import build_crop
from pipelines.economic_census import (
    ECONOMIC_CENSUS_TABLES,
    create_economic_census_source,
    fetch_economic_census_ids,
)
from pipelines.fishery import build_fishery
from pipelines.forestry import build_forestry
from pipelines.industry_code import build_industry_code
from pipelines.job_placement import build_job_placement
from pipelines.kaigo_service import build_kaigo_service
from pipelines.loaded_tables import load_changed, loaded_updated_dates, refetch_all
from pipelines.local_finance import build_local_finance
from pipelines.manufacture import (
    create_manufacture_source,
    fetch_manufacture_ids,
)
from pipelines.mesh_boundary import download_mesh_boundary
from pipelines.mesh_stats import (
    MESH_STATS_TABLES,
    create_mesh_source,
    fetch_mesh_ids,
)
from pipelines.meta_info import meta_info_resource
from pipelines.monthly_labor import build_monthly_labor
from pipelines.production import build_production
from pipelines.release_schedule import load_release_schedule
from pipelines.resident_registry import build_resident_registry
from pipelines.school import build_school
from pipelines.school_health import build_school_health
from pipelines.ssds import load_tables
from pipelines.stats_list import fetch_updated_ids, stats_list_resource
from pipelines.trade import build_trade_recent
from pipelines.traffic_accident import build_traffic_accident
from pipelines.wage_structure import build_wage_structure
from pipelines.welfare_facility import build_welfare_facility

logger = logging.getLogger("pipelines")


def dbt_build(select: str | None = None):
    """dbt をビルドする。select を渡すとそのノードだけをビルドする。

    docs generate は公開に要る catalog.json を作るので、select の有無によらず回す。
    """
    dbt = dbtRunner()

    result = dbt.invoke(["deps"])
    if not result.success:
        raise SystemExit("dbt deps failed")

    result = dbt.invoke(["build"] + (["--select", select] if select else []))
    if not result.success:
        raise SystemExit("dbt build failed")

    result = dbt.invoke(["docs", "generate"])
    if not result.success:
        raise SystemExit("dbt docs generate failed")


def main():
    with open(Path(__file__).parent / "tables.yml") as f:
        tables_config = yaml.safe_load(f)

    # 1. 国勢調査境界データ (Shapefile DL)
    logger.info("1/33: census_boundary (国勢調査境界データ)")
    download_boundary("data/census_boundary")

    # 2. 1kmメッシュ境界データ (統計GIS GML DL、API 不要)
    logger.info("2/33: mesh_boundary (1kmメッシュ境界データ)")
    download_mesh_boundary("data/mesh_boundary")

    # 3. 日本標準産業分類 (e-Stat 統計分類 CSV DL、API 不要)
    logger.info("3/33: industry_code (日本標準産業分類)")
    build_industry_code("data/industry_code")
    logger.info("3/33: classification_code (職業・商品・ICD-10 などの統計分類)")
    build_classification_code("data/classification_code")

    pipeline = create_pipeline()
    prune_pipeline_state(pipeline)
    app_id = os.environ["ESTAT_API_KEY"]

    # 4. 統計表カタログ (全件取得)
    logger.info("4/33: stats_list (統計表カタログ)")
    info = pipeline.run(stats_list_resource(app_id))
    logger.info(f"  {info}")

    # 5. メタ情報 (直近3日間に更新された統計表のみ)
    logger.info("5/33: meta_info (メタ情報)")
    updated_ids = fetch_updated_ids(app_id, days=3)
    if updated_ids:
        info = pipeline.run(meta_info_resource(app_id, updated_ids))
        logger.info(f"  {info}")
    else:
        logger.info("  skip (no updates)")

    # 6. 社会・人口統計体系(SSDS) データ
    logger.info("6/33: ssds (社会・人口統計体系)")
    load_tables(pipeline, app_id, tables_config)

    # 8〜9 は数年に 1 度しか変わらないので、e-Stat の更新日が前回の取り込みから
    # 変わった表だけを取得する。毎月 1 日は全表を取り直す (pipelines/loaded_tables.py)
    loaded = {} if refetch_all(date.today()) else loaded_updated_dates(pipeline)

    # 7. 国勢調査 小地域(町丁・字等)統計データ
    logger.info("7/33: census_small_area (小地域統計)")
    load_small_area(app_id, refresh=refetch_all(date.today()))
    # 令和7年は統計表データベースに無く、配布されている CSV を都道府県ごとに取り込む
    load_small_area_2025(refresh=refetch_all(date.today()))

    # 8. 国勢調査・経済センサス 1kmメッシュ統計データ
    logger.info("8/33: mesh_stats (1kmメッシュ統計)")
    # fetch_mesh_ids は 0 件のとき例外を投げる。表題が変わってロードが飛ばされても
    # dbt は前回分でビルドが通ってしまい、CI が緑のままテーブルが更新されなくなるため。
    for spec in MESH_STATS_TABLES:
        tables = fetch_mesh_ids(
            app_id, spec["stats_code"], spec["statistics_name"], spec["table_name"]
        )
        load_changed(
            pipeline,
            spec["name"],
            tables,
            loaded,
            lambda ids, spec=spec: create_mesh_source(
                app_id, ids, spec["name"], spec["primary_key"]
            ),
        )

    # 9. 国勢調査 市区町村・都道府県別 基本集計
    logger.info("9/33: census_municipality (市区町村・都道府県別 基本集計)")
    ids = fetch_municipality_ids(app_id, MUNICIPALITY_TABLES)
    info = pipeline.run(create_municipality_source(app_id, ids))
    logger.info(f"  {info}")

    # 10. 住民基本台帳に基づく人口・世帯数・人口動態・年齢階級別人口
    logger.info("10/33: resident_registry (住民基本台帳 人口・世帯数・人口動態・年齢階級別人口)")
    build_resident_registry("data/resident_registry", app_id)

    # 11. 経済センサス‐活動調査 産業横断的集計
    logger.info("11/33: economic_census (経済センサス 産業横断的集計)")
    ids = fetch_economic_census_ids(app_id, ECONOMIC_CENSUS_TABLES)
    info = pipeline.run(create_economic_census_source(app_id, ids))
    logger.info(f"  {info}")

    # 12. 国勢調査 従業地・通学地による人口・就業状態等集計
    logger.info("12/33: census_commuting (従業地・通学地集計)")
    ids = fetch_municipality_ids(app_id, COMMUTING_TABLES, context="census_commuting")
    info = pipeline.run(create_commuting_source(app_id, ids))
    logger.info(f"  {info}")

    # 13. 工業統計調査 市区町村別、産業中分類別統計
    logger.info("13/33: manufacture (工業統計調査 市区町村別・産業中分類別)")
    manufacture_ids = fetch_manufacture_ids(app_id)
    info = pipeline.run(create_manufacture_source(app_id, manufacture_ids))
    logger.info(f"  {info}")

    # 14. 地方財政状況調査 決算収支・財政力
    logger.info("14/33: local_finance (地方財政状況調査)")
    build_local_finance("data/local_finance", app_id)

    # 15. 社会福祉施設等調査 施設数・定員・在所者数・従事者数
    logger.info("15/33: welfare_facility (社会福祉施設等調査)")
    build_welfare_facility("data/welfare_facility", app_id)

    # 16. 介護サービス施設・事業所調査 介護保険施設数・定員・居宅サービス等の事業所数
    logger.info("16/33: kaigo_service (介護サービス施設・事業所調査)")
    build_kaigo_service("data/kaigo_service", app_id)

    # 17. 賃金構造基本統計調査 都道府県別・産業別の賃金
    logger.info("17/33: wage_structure (賃金構造基本統計調査)")
    build_wage_structure("data/wage_structure", app_id)

    # 18. 学校基本調査 小学校・中学校の学年別児童生徒数
    logger.info("18/33: school (学校基本調査)")
    build_school("data/school", app_id)

    # 19. 学校保健統計調査 都道府県別の身長・体重
    logger.info("19/33: school_health (学校保健統計調査)")
    build_school_health("data/school_health", app_id)

    # 20. 作物統計調査 野菜の都道府県別 (getStatsList + getStatsData)
    logger.info("20/33: crop (作物統計調査 野菜)")
    # 更新日が前回と同じ表は、前回置いた応答を使う。毎月 1 日は全表を取り直す
    build_crop(
        "data/crop", app_id, pipeline=pipeline, refetch_all=refetch_all(date.today())
    )

    # 21. 建設工事受注動態統計調査 公共工事の発注機関別・施工都道府県別請負契約額
    logger.info("21/33: construction_orders (建設工事受注動態統計調査 公共工事)")
    build_construction_orders("data/construction_orders", app_id)

    # 22. 普通貿易統計 品別国別表のうち、手元で取り込んだ年 (local_tables.yml の trade グループの
    # through_year) より後の年。年の途中は毎月データセットが差し替わり、確報で前の月も直るので、
    # 毎回取り直して置き換える
    logger.info("22/33: trade (普通貿易統計 品別国別表 新しい年)")
    with open(Path(__file__).parent / "local_tables.yml") as f:
        trade_group = yaml.safe_load(f)["groups"]["trade"]
    build_trade_recent("data/trade", app_id, int(trade_group["catalog_filter"]["through_year"]))

    # 23. 商業動態統計調査 業種別商業販売額。全期間が 1 つの Excel (約 0.4MB) で、毎月の公表で
    # 過去の月も直るので、毎回取り直して置き換える
    logger.info("23/33: commerce (商業動態統計調査 業種別商業販売額)")
    build_commerce_sales("data/commerce", app_id)

    # 24. 経済産業省生産動態統計 月報の統計表（2022年から）。年ごとに最新の月のファイルを取り直す
    logger.info("24/33: production (経済産業省生産動態統計)")
    build_production("data/production", app_id)

    # 25. 一般職業紹介状況（職業安定業務統計） 都道府県（受理地・就業地）別の労働市場関係指標。
    # 全期間が 2 つの Excel (約 4MB) で、季節調整値は毎年 1 月分の公表で過去の月も直るので、毎回取り直して置き換える
    logger.info("25/33: job_placement (一般職業紹介状況)")
    build_job_placement("data/job_placement", app_id)

    # 26. 交通事故統計月報 表4-1。訂正を反映するため、毎回すべての月の CSV を取り直す
    logger.info("26/33: traffic_accident (交通事故統計月報)")
    build_traffic_accident("data/traffic_accident", app_id)

    # 27. 宿泊旅行統計調査 第2表。年確定と第2次速報の Excel を取り直す
    logger.info("27/33: accommodation (宿泊旅行統計調査)")
    build_accommodation("data/accommodation")

    # 28. 漁業・養殖業生産統計。確定後の訂正でファイルが差し替わるので、毎回全部の年を取り直す
    logger.info("28/33: fishery (漁業・養殖業生産統計)")
    build_fishery("data/fishery")

    # 29. 木材統計調査の素材生産量、特用林産物生産統計調査のきのこ・山菜・木炭などの生産量
    logger.info("29/33: forestry (丸太・きのこ・山菜・木炭などの生産量)")
    build_forestry("data/forestry")

    # 30. 全国がん登録の年齢階級別罹患数。過去の年のファイルも差し替わることがあるので、毎回全部の年を取り直す
    logger.info("30/33: cancer_registry (全国がん登録)")
    build_cancer_registry("data/cancer_registry")

    # 31. 毎月勤労統計調査 長期時系列表の実数と指数。全期間が 2 つの CSV (約 38MB) で、毎月の確報で
    # 過去の月も改訂されるので、毎回取り直して置き換える
    logger.info("31/33: monthly_labor (毎月勤労統計調査)")
    build_monthly_labor("data/monthly_labor", app_id)

    # 32. 政府統計の公表予定。過去の月の一覧は行が減るので、取得した行を積む
    logger.info("32/33: release_schedule (政府統計の公表予定)")
    load_release_schedule(pipeline)

    # 33. dbt ビルド
    logger.info("33/33: dbt build")
    dbt_build()


if __name__ == "__main__":
    main()

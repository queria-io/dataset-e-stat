# e-Stat 統計データ

政府統計の総合窓口（e-Stat）のAPI、統計表ファイル、統計GISと、観光庁が配布する統計表ファイルから取得した日本の公的統計を、SQLで検索・集計できるデータセットです。社会・人口統計体系（SSDS）を中心に、国勢調査、経済センサス、人口動態調査など約30の統計をスキーマごとに収録しています。

## 出典と利用条件

- [e-Stat（政府統計の総合窓口）](https://www.e-stat.go.jp/)と[統計GIS](https://www.e-stat.go.jp/gis)
- 各統計の作成府省（総務省統計局・経済産業省・厚生労働省・国税庁・農林水産省・国土交通省など）

e-Stat提供のデータには[政府標準利用規約（第2.0版）](https://www.e-stat.go.jp/terms-of-use)が適用されます。`accommodation` スキーマは[観光庁「宿泊旅行統計調査」](https://www.mlit.go.jp/kankocho/tokei_hakusyo/shukuhakutokei.html)の配布物をQueriaが加工して作成したもので、[観光庁の利用条件（公共データ利用規約第1.0版）](https://www.mlit.go.jp/kankocho/site-policy.html)が適用されます。`business_register` スキーマは[総務省統計局「年次フレームを活用した中間年経済構造統計（試算値）」](https://www.stat.go.jp/info/kenkyu/jsdb/register_index.html)の配布物をQueriaが加工して作成したもので、[統計局ホームページの利用規約（公共データ利用規約第1.0版）](https://www.stat.go.jp/info/riyou.html)が適用されます。

このサービスは、政府統計総合窓口(e-Stat)のAPI機能を使用していますが、サービスの内容は国によって保証されたものではありません。

## スキーマ

スキーマごとのテーブルの構成・列・注意は、右の列のページにまとめています。

| スキーマ | 内容 | 説明 |
| --- | --- | --- |
| `social_demographic_statistics` | 社会・人口統計体系。都道府県・市区町村別の11分野の指標 | [説明](docs/ssds/index.md) |
| `cpi` | 消費者物価指数 | [2025年基準](models/cpi/mart/cpi_price_indexes_by_item_2025_base.fdl.md)、[2020年基準](models/cpi/mart/cpi_price_indexes_by_item.fdl.md) |
| `corporate_finance` | 法人企業統計調査 | [説明](docs/corporate_finance/index.md) |
| `catalog` | 統計表カタログ、政府統計の公表予定 | [説明](docs/catalog.md) |
| `census` | 国勢調査（小地域・市区町村・昼夜間人口・通勤通学・5年前の常住地・メッシュ） | [説明](docs/census/index.md) |
| `boundary` | 町丁・字等（2020年と2015年、飛び地・島を含む）と1km・250mメッシュの境界 | [説明](docs/boundary/index.md) |
| `code` | 標準地域コードと統計分類（産業・職業・商品・ICD-10 など） | [説明](docs/code/index.md) |
| `resident_registry` | 住民基本台帳の人口・世帯数・人口動態・年齢階級別人口 | [説明](models/resident_registry/mart/resident_registry_population_by_city_annual.fdl.md) |
| `economic_census` | 経済センサス‐活動調査・基礎調査 | [説明](docs/economic_census/index.md) |
| `economic_structure` | 経済構造実態調査 | [説明](docs/economic_structure/index.md) |
| `business_register` | 中間年経済構造統計（試算値）。事業所母集団データベースの年次フレームから集計した市区町村別の事業所数・従業者数 | [説明](docs/business_register/index.md) |
| `enterprise_activity` | 経済産業省企業活動基本調査 | [説明](docs/enterprise_activity/index.md) |
| `household` | 家計調査 | [説明](docs/household/index.md) |
| `labor` | 労働力調査 | [説明](docs/labor/index.md) |
| `production` | 経済産業省生産動態統計 | [説明](models/production/mart/production_output_shipments_and_inventory_by_product_monthly.fdl.md) |
| `manufacture` | 工業統計調査 | [説明](models/manufacture/mart/manufacture_manufacturing_by_industry_and_city_annual.fdl.md) |
| `foreign_residents` | 在留外国人統計（都道府県別・半期末） | [説明](docs/foreign_residents/index.md) |
| `migration` | 住民基本台帳人口移動報告 | [説明](docs/migration/index.md) |
| `local_finance` | 地方財政状況調査 | [説明](docs/local_finance/index.md) |
| `retail_price` | 小売物価統計調査 | [説明](models/retail_price/mart/retail_price_average_prices_by_item_and_city_annual.fdl.md) |
| `welfare_facility` | 社会福祉施設等調査 | [説明](models/welfare_facility/mart/welfare_facility_facilities_by_type_and_prefecture_annual.fdl.md) |
| `long_term_care_services` | 介護サービス施設・事業所調査 | [説明](docs/kaigo_service/index.md) |
| `long_term_care_insurance` | 介護保険事業状況報告 | [説明](docs/kaigo_insurance/index.md) |
| `medical_facility` | 医療施設調査 | [説明](models/medical_facility/mart/medical_facility_medical_facilities_by_city_annual.fdl.md) |
| `employment_structure` | 就業構造基本調査 | [説明](models/employment_structure/mart/employment_structure_population_by_employment_status.fdl.md) |
| `wage_structure` | 賃金構造基本統計調査 | [説明](docs/wage_structure/index.md) |
| `private_salary` | 民間給与実態統計調査 | [説明](models/private_salary/mart/private_salary_salary_earners_by_industry_and_salary_class_annual.fdl.md) |
| `school` | 学校基本調査 | [説明](docs/school/index.md) |
| `school_health` | 学校保健統計調査 | [説明](models/school_health/mart/school_health_height_and_weight_by_age_and_prefecture_annual.fdl.md) |
| `business_outlook` | 法人企業景気予測調査 | [説明](docs/business_outlook/index.md) |
| `building_starts` | 建築着工統計調査 | [説明](models/building_starts/mart/building_starts_construction_starts_by_use_and_city_annual.fdl.md) |
| `commerce` | 商業動態統計調査 | [説明](models/commerce/mart/commerce_sales_by_business_monthly.fdl.md) |
| `service_industry` | サービス産業動態統計調査（全国・産業別の月次売上高） | [説明](models/service_industry/mart/service_industry_sales_by_industry_monthly.fdl.md) |
| `job_placement` | 一般職業紹介状況（職業安定業務統計） | [説明](docs/job_placement/index.md) |
| `construction` | 建設総合統計・建設工事受注動態統計調査 | [説明](docs/construction/index.md) |
| `rail_transport` | 鉄道輸送統計調査 | [説明](models/rail_transport/mart/rail_transport_passengers_by_operator_type_monthly.fdl.md) |
| `traffic_accident` | 交通事故統計月報（都道府県別の月中の発生件数・死者数・負傷者数） | [説明](docs/traffic_accident/index.md) |
| `accommodation` | 宿泊旅行統計調査（都道府県別・月別の延べ宿泊者数） | [説明](docs/accommodation/index.md) |
| `port` | 港湾調査 | [説明](models/port/mart/port_cargo_tonnage_by_port_annual.fdl.md) |
| `patient_survey` | 患者調査（令和5年・傷病分類別の受療率、ICD-10 のコード別の患者数） | [受療率](models/patient_survey/mart/patient_survey_patient_rates_by_disease_and_prefecture.fdl.md)・[患者数](models/patient_survey/mart/patient_survey_patients_by_icd10_code.fdl.md) |
| `cancer_registry` | 全国がん登録（都道府県別・年齢階級別のがん罹患数） | [説明](models/cancer_registry/mart/cancer_registry_incidence_by_age_and_prefecture_annual.fdl.md) |
| `population_estimates` | 人口推計 | [説明](models/population_estimates/mart/population_estimates_population_by_prefecture_annual.fdl.md) |
| `housing_survey` | 住宅・土地統計調査 | [年収階級別の主世帯数](models/housing_survey/mart/housing_survey_households_by_income_class_and_tenure_and_city.fdl.md)、[空き家数](models/housing_survey/mart/housing_survey_vacant_homes_by_city.fdl.md)、[最寄りの医療機関までの距離別の主世帯数](models/housing_survey/mart/housing_survey_households_by_household_type_and_medical_distance.fdl.md) |
| `trade` | 普通貿易統計（品別国別表） | [説明](models/trade/mart/trade_exports_imports_by_commodity_and_country_monthly.fdl.md) |
| `crop` | 作物統計調査（野菜） | [説明](models/crop/mart/crop_vegetable_production_by_prefecture_annual.fdl.md) |
| `fishery` | 漁業・養殖業生産統計 | [説明](models/fishery/mart/fishery_production_by_prefecture_annual.fdl.md) |
| `forestry` | 木材統計調査・特用林産物生産統計調査 | [丸太](models/forestry/mart/forestry_roundwood_production_by_prefecture_annual.fdl.md)、[きのこ](models/forestry/mart/forestry_mushroom_production_by_prefecture_annual.fdl.md)、[山菜・わさび・竹・うるし・木炭など](models/forestry/mart/forestry_special_product_production_by_prefecture_annual.fdl.md) |
| `household_structure` | 全国家計構造調査 | [年収階級別の消費支出](models/household_structure/mart/household_structure_expenditure_by_income_class.fdl.md)、[貯蓄現在高階級別の世帯](models/household_structure/mart/household_structure_households_by_savings_class_and_prefecture.fdl.md)、[住居の所有関係別の資産・負債](models/household_structure/mart/household_structure_assets_by_type_and_tenure.fdl.md) |
| `time_use` | 社会生活基本調査 | [説明](models/time_use/mart/time_use_average_time_by_activity_and_prefecture.fdl.md) |
| `livelihood_survey` | 国民生活基礎調査 | [説明](models/livelihood_survey/mart/livelihood_survey_average_income.fdl.md) |
| `vital_statistics` | 人口動態調査 | [説明](docs/vital_statistics/index.md) |
| `energy_consumption` | エネルギー消費統計調査 | [説明](docs/energy_consumption/index.md) |

## 使い方

都道府県の総人口（SSDS の A1101）を最新年で並べる:

```sql
SELECT area_name, year, value AS population
FROM e_stat.social_demographic_statistics.population_and_households_by_prefecture_annual
WHERE item_code = 'A1101' AND area_code <> '00000'
QUALIFY year = max(year) OVER ()
ORDER BY value DESC;
```

## 注意

- 多くのテーブルは全国・都道府県・市区町村・政令指定都市の区などの行を同じ列に持ちます。絞らずに合計すると何重にも数えるので、地域の階層で絞ってから集計してください。
- `code.industry2013` は平成25年改定の日本標準産業分類の中分類と細分類について、コードから表示名を引ける表です。
- [住民基本台帳の市区町村コードの参照先](semantics/municipalities.ossie.yaml)を Ossie で記述しています。`resident_registry.population_by_city_annual` の `area_code` は `lg_code.main.cities5.id`、`local_government_code` は `lg_code.main.cities6.id` を参照します。今の市区町村・行政区を対象とするため、全国・郡などの集計行や過去の廃止コードには対応する行がない場合があります。過去の名称は `code.municipality_names` で調べられます。
- `soumu.code.municipalities` などの 5 桁の地域コードは、全国地方公共団体コード（6 桁、チェックディジット付き）とは別の体系です。`lg_code` や `address_br` と結合するときは桁と体系を統一してください。
- 令和2年国勢調査の小地域の `area_code` は `boundary.small_area_boundaries` の `key_code` と同じ体系です。平成27年の `population_by_age_and_small_area_2015` は平成27年のコードで、境界やコードが変わった地域では一致しません。平成27年の境界は `boundary.small_area_boundary_parts_2015` にあります。令和7年の `_and_small_area_2025`・`_by_small_area_2025` の表も令和7年のコードで、浜松市の区などは一致しません。小地域の統計を地図に載せるときはこの列で結合します。
- 飛び地や島を含めて位置から町丁・字等を検索するときは、[`boundary.small_area_boundary_parts`](docs/boundary/index.md) を使います。

## 更新の確認

手元で取り込んだ統計表は毎週、e-Stat の更新日と照合します。住民基本台帳人口移動報告の参考表は統計表一覧でまとめて確認します。[更新の手順](CONTRIBUTING.md)に確認方法をまとめています。

## 差分更新

### e-Stat からの取得

`tables.yml` の `incremental: true` を指定した84表は、統計表一覧の更新日（`TABLE_INF.UPDATED_DATE`）と取得条件を前回の取り込み完了時に dlt に保存した記録と比べます。取り込み先の表と記録があり、更新日と条件が同じなら取得を省きます。同じ更新日のまま再訂正された値は、次に更新日が変わるまで検知できません。

取得対象の表は、`api_params` の絞り込みと `initial_time` の開始期を守って全期間を取り直し、表ごと置き換えます。これにより、過年度の追加・訂正と原典から削除された行を反映します。`refresh_group` が同じ表は、変更された表がすべてそろった回にまとめて切り替えます。家計支出、人口移動、法人企業統計の四半期の3表、社会生活基本調査の2006年・2016年・2021年（調査年別）、令和7年国勢調査の移動人口の計7組です。指定のない表は1表ずつ扱います。

全件を一度に取り直すと Sync の上限（360分）を超えるため、取り込み先の有無で取得量を決めます。

- 取り込み先が1表でもない組は、dbt が全表を参照できるよう、ページ数を制限せずにその回で取得を終えます。これらのページは既存の組の上限に数えません。
- 全表がある組は、取り込み済みの更新日の記録がない場合も、全組合わせて1回の Sync で70ページ（各最大10万行）まで取得します。途中の行と再開位置を別に保存し、全件がそろうまで前回の表と取り込み済みの更新日を維持します。

再開時に更新日や条件が変わっていたら、先頭から取り直します。保存時と総件数が違うときは途中の行と位置を捨て、残りのページ数があればその回に、なければ次回に先頭から取り直します。取得中に総件数が変わった場合も途中の行を破棄し、既存の組は次回に、新設表を含む組はその回に一度だけやり直します。件数が同じでも行の位置がずれることがあるため、どの表も置き換える前に主キーの重複を調べ、重複があれば同じようにやり直します。既存の組のやり直しは警告としてログに出し、ほかの組の取得は続けます。

### 2026-12-27 の取得処理の修正

従来は表内の最新の時間軸コード（`time`）以降だけを取得していたため、一部の指標が先に更新されると、後から公表された過年度の値や訂正を取り逃していました。

社会・人口統計体系の `social_demographic_statistics.administrative_base_by_city_annual` の2022年度では、[原典（0000020204）](https://www.e-stat.go.jp/dbview?sid=0000020204)の84指標・157,914行に対し、修正前の公開表は4指標・7,652行で、80指標・150,262行が欠けていました。これはこの表の2022年度だけの差です。

### 公開表の書き換え

次のテーブルは 800 万〜7,200 万行あるので、毎日のビルドでは変わった分だけを書き直します（dataset-shared の `replace_partitions`）。毎回すべての行を作ってから前のバージョンと比べるので、結果は全件を作り直したときと同じです。

| テーブル | 分割 |
| --- | --- |
| `boundary.mesh_250m_boundaries` | 1 次メッシュ（`mesh_80km_code`） |
| `census.population_by_mesh_250m` | 1 次メッシュ（`mesh_80km_code`） |
| `migration.movers_by_origin_city_annual` | 年（`year`） |
| `migration.movers_by_destination_city_annual` | 年（`year`） |

## ライセンス

このリポジトリのコードのライセンスは [MIT](LICENSE.md) です。データには適用されません。データの利用条件は、出典の説明を確認してください。

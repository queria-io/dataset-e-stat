---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: manufacture.manufacturing_by_industry_and_city_annual
title:
  ja: 市区町村別 産業中分類別の事業所数・従業者数・製造品出荷額等（工業統計調査）
  en: Establishments, employees, and shipments by industry (middle group) and municipality
    (Census of Manufacture)
description:
  ja: '工業統計調査の、都道府県・市区町村ごとの製造業の事業所数・従業者数・製造品出荷額等を、産業中分類別に2008年から2020年まで持つテーブルです。従業者4人以上の事業所が対象です。


    - 金額は前年の実績のことがあるので、年で並べるときは amount_reference_year を使ってください

    - 秘匿で金額の内訳が欠けるので、総数は製造業計の行を読んでください

    - 都道府県と市区町村の行が同じ列に並ぶので、area_level で絞ってから合計してください'
  en: 'The number of manufacturing establishments, employees, and value of manufactured
    goods shipments of prefectures and municipalities in the Census of Manufacture,
    by industry (middle group), from 2008 to 2020. It covers establishments with 4
    or more employees.


    - Amounts can be those of the previous year, so use amount_reference_year when
    you order by year.

    - Suppression leaves gaps in the breakdown of amounts, so read the total from
    the row for all manufacturing.

    - Prefecture rows and municipality rows are in the same column, so filter by area_level
    before you sum.'
topics:
- e-stat
- 工業統計調査
- 製造業
- 事業所
- 従業者数
- 製造品出荷額
- 産業中分類
- 市区町村
- 都道府県
primary_key:
- survey_year
- area_code
- industry_code
sources:
- statistics-00550010
columns:
- name: survey_year
  title:
    ja: 調査年
    en: Survey year
  description:
    ja: 調査年。2008〜2010・2012〜2014・2017〜2020の10年。2011年・2015年・2016年は経済センサス‐活動調査の実施年で工業統計調査が行われていない。事業所数と従業者数はこの年の時点（2014年までは12月31日現在、2017年以降は6月1日現在）
    en: 'Survey year. 10 years: 2008-2010, 2012-2014 and 2017-2020. 2011, 2015 and
      2016 were years of the Economic Census for Business Activity, and the Census
      of Manufactures was not conducted. The number of establishments and persons
      employed are as of this year (as of December 31 through 2014, and June 1 from
      2017)'
- name: amount_reference_year
  title:
    ja: 金額の実績年
    en: Actual year of amount
  description:
    ja: 金額の項目が対象とする実績年。2014年までは survey_year と同じ、2017年以降は survey_year - 1。2017年調査から調査期日が翌年6月1日に変わり、経理事項は前年1〜12月の実績になった。金額を年で並べるときはこの列を使う
    en: Actual year covered by the amount items. Same as survey_year through 2014,
      and survey_year - 1 from 2017. From the 2017 survey the survey date changed
      to June 1 of the following year, and accounting items became actuals for January-December
      of the previous year. Use this column when arranging amounts by year
- name: area_code
  title:
    ja: 標準地域コード（5桁）
    en: Standard area code (5 digits)
  description:
    ja: 標準地域コード。都道府県は 13000 のように市区町村部が 000。population_and_households_by_city_2020
      の area_code・soumu.code.municipalities の area_code と同じ体系。全国の行は無い
    en: Standard area code. Prefectures have 000 in the municipality part, like 13000.
      Same system as area_code in population_and_households_by_city_2020 and area_code
      in soumu.code.municipalities. There is no nationwide row
  entity: jp.city
- name: area_name
  title:
    ja: 地域名
    en: Area name
  description:
    ja: 地域の名称。2012年までは政令指定都市の区が市名を含まず（中央区）、2013年以降は含む（札幌市中央区）。年をまたぐ集計は名称でなく area_code
      で束ねる
    en: Name of the area. Up to 2012, wards of designated cities do not include the
      city name ("中央区" (Chuo Ward)); from 2013 they do ("札幌市中央区" (Chuo Ward, Sapporo)).
      For aggregation across years, group by area_code rather than name
- name: area_level
  title:
    ja: 地域の粒度
    en: Area granularity
  description:
    ja: area_code の粒度。prefecture=都道府県（47）、municipality=市・町村・東京特別区（13100）、ward=政令指定都市の行政区・特別区。日本全域をちょうど1回覆うのは
      prefecture だけ、または municipality だけで、ward は municipality の内訳
    en: Granularity of area_code. prefecture=prefecture (47), municipality=city, town,
      village and the Tokyo special ward area (13100), ward=ward of a designated city
      (administrative ward) and special ward. Only prefecture, or only municipality,
      covers all of Japan exactly once, and ward is a breakdown of municipality
- name: parent_area
  title:
    ja: 上位地域の標準地域コード
    en: Standard area code of the parent area
  description:
    ja: 1つ上の階層の area_code。市区町村の親は都道府県、行政区の親はその市、特別区の親は東京特別区（13100）。都道府県は NULL
    en: area_code of the level one up. The parent of a municipality is the prefecture,
      of an administrative ward its city, of a special ward Tokyo's special wards
      (13100). NULL for prefectures
- name: industry_code
  title:
    ja: 産業中分類コード
    en: Industry major group code
  description:
    ja: 産業中分類のコード。00=製造業計、09〜32=中分類24区分。日本標準産業分類 第12回改定以降のコードで、収録している2008〜2020年は同じコードが同じ産業を指す
    en: Manufacturing industry intermediate group code. 00=manufacturing total, 09
      to 32=24 intermediate group categories. Codes from the 12th revision of the
      Japan Standard Industrial Classification onward; in the included years 2008
      to 2020, the same code refers to the same industry
- name: industry_name
  title:
    ja: 産業中分類
    en: Industry major group
  description:
    ja: industry_code に対応する産業の名称
    en: Name of the industry corresponding to industry_code
- name: industry_level
  title:
    ja: 産業分類の階層
    en: Industry classification level
  description:
    ja: 産業分類の階層。1=製造業計、2=中分類。重複なく製造業を覆うのは industry_level = 2 の24区分で、その和が製造業計に一致するのは事業所数と従業者数だけ
    en: Industry classification level. 1=manufacturing total, 2=intermediate group.
      The 24 categories with industry_level = 2 cover manufacturing without overlap,
      and their sum matches the manufacturing total only for number of establishments
      and number of persons employed
- name: establishments
  title:
    ja: 事業所数
    en: Number of establishments
  description:
    ja: 事業所数（従業者4人以上）。欠測が無く、中分類の和が製造業計に一致する
    en: Number of establishments (4 or more persons employed). No missing values,
      and the sum of middle groups matches the manufacturing total
- name: establishments_30_to_299
  title:
    ja: 事業所数（従業者30〜299人）
    en: Number of establishments (30-299 persons employed)
  description:
    ja: 事業所数のうち従業者30〜299人の事業所（事業所）。該当が無い行は NULL
    en: Of the number of establishments, those with 30-299 persons employed (establishments).
      NULL for rows with none applicable
- name: establishments_300_or_more
  title:
    ja: 事業所数（従業者300人以上）
    en: Number of establishments (300 or more persons employed)
  description:
    ja: 事業所数のうち従業者300人以上の事業所（事業所）。該当が無い行は NULL
    en: Of the number of establishments, those with 300 or more persons employed (establishments).
      NULL for rows with none applicable
- name: employees
  title:
    ja: 従業者数
    en: Number of persons employed
  description:
    ja: 従業者数（人）。欠測が無く、中分類の和が製造業計に一致する
    en: Number of persons employed (persons). No missing values, and the sum of the
      major groups matches the manufacturing total
- name: cash_earnings_10k_yen
  title:
    ja: 現金給与総額
    en: Total cash earnings
  description:
    ja: 現金給与総額（万円、amount_reference_year の1〜12月実績）。事業所が少ない区分は秘匿され NULL が入るため、中分類の和は製造業計に届かない
    en: Total cash earnings (10,000 yen, actual for January to December of amount_reference_year).
      Categories with few establishments are suppressed and NULL, so the sum of intermediate
      groups does not reach the manufacturing total
- name: material_cost_10k_yen
  title:
    ja: 原材料使用額等
    en: Value of raw materials used, etc.
  description:
    ja: 原材料使用額等（万円、amount_reference_year の1〜12月実績）。事業所が少ない区分は秘匿され NULL が入る
    en: Value of raw materials used etc. (in units of 10,000 yen, actual results for
      January to December of amount_reference_year). Categories with few establishments
      are suppressed and contain NULL
- name: shipment_value_10k_yen
  title:
    ja: 製造品出荷額等
    en: Value of manufactured goods shipments etc.
  description:
    ja: 製造品出荷額等（万円、amount_reference_year の1〜12月実績）。事業所が少ない区分は秘匿され NULL が入るため、中分類の和は製造業計に届かない
    en: Value of manufactured goods shipments, etc. (10,000 yen, actual for January-December
      of amount_reference_year). Suppressed and NULL for categories with few establishments,
      so the sum of the 2-digit industry groups does not reach the manufacturing total
- name: other_income_10k_yen
  title:
    ja: その他収入額
    en: Other income amount
  description:
    ja: 製造品出荷額等のうちその他収入額（万円）。2014年までの統計表にしかなく、2017年以降は NULL
    en: Other revenue within the value of manufactured goods shipments, etc. (10,000
      yen). Only in statistical tables through 2014; NULL from 2017
- name: gross_value_added_10k_yen
  title:
    ja: 粗付加価値額
    en: Gross value added
  description:
    ja: 粗付加価値額（万円、amount_reference_year の1〜12月実績）。事業所が少ない区分は秘匿され NULL が入る。負の値をとる行がある
    en: Gross value added (10,000 yen, actual for January-December of amount_reference_year).
      Suppressed and NULL for categories with few establishments. Some rows have negative
      values
- name: tangible_fixed_assets_10k_yen
  title:
    ja: 有形固定資産年末現在高
    en: Year-end balance of property, plant and equipment
  description:
    ja: 有形固定資産年末現在高（従業者30人以上、万円）。2014年までの統計表にしかなく、2017年以降は NULL
    en: Year-end value of tangible fixed assets (establishments with 30 or more persons
      employed, 10,000 yen). Only in statistical tables up to 2014; NULL from 2017
---
# 工業統計調査 市区町村別・産業中分類別統計（manufacture スキーマ）

市区町村ごとの製造業を、産業中分類別に毎年数えた表です。製造品出荷額等が市区町村×産業の粒度で毎年そろうのはこの調査だけで、2008年から2020年までの10年分を収録しています。ある街のものづくりが何で成り立っているか、どの産業が減ってどの産業が残ったかを見るときに使います。

| テーブル | 内容 | 区分の列 | 主な値 |
|---------|------|---------|-------|
| manufacturing_by_industry_and_city_annual | 都道府県・市区町村・区別、産業中分類別の製造業統計 | survey_year / amount_reference_year / area_code / industry_code | establishments / employees / shipment_value_10k_yen |

従業者4人以上の事業所が対象です。201,323行あり、1地域につき製造業計 + 該当のある産業中分類の縦持ちです。

出典: [工業統計調査](https://www.e-stat.go.jp/statistics/00550010) 確報 市区町村編／地域別 市区町村別、産業中分類別統計表

## 収録している年

| 年 | 2008 | 2009 | 2010 | 2011 | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 収録 | ○ | ○ | ○ | — | ○ | ○ | ○ | — | — | ○ | ○ | ○ | ○ |

2011年・2015年・2016年は経済センサス‐活動調査の実施年で、工業統計調査が行われていません。2020年確報が最後で、以降この調査は行われていません。

2007年以前は収録していません。日本標準産業分類 第12回改定（2008年適用）で繊維工業と衣服製造業が統合され、以降の中分類コードが1つずつ繰り上がったためです。同じコードが2007年と2008年で別の産業を指し（`26` は2007年が一般機械器具製造業、2008年以降が生産用機械器具製造業）、コードで時系列を引くと黙って別の産業が混ざります。

## 件数と金額で対象期間が違う

2017年調査から調査期日が12月31日から翌年6月1日に変わり、事業所数・従業者数は調査年の6月1日現在、現金給与総額・製造品出荷額等などの経理事項は前年1〜12月の実績になりました。2020年確報の製造品出荷額等は2019年実績です。2014年までは12月31日現在と当年1〜12月の実績で、調査年と実績年が同じでした。

同じ1行の中で件数と金額の対象期間がずれます。金額を年で並べるときは `survey_year` ではなく `amount_reference_year` を使います。

| survey_year | 2008 | … | 2014 | 2017 | 2018 | 2019 | 2020 |
|---|---|---|---|---|---|---|---|
| 件数の時点 | 2008-12-31 | … | 2014-12-31 | 2017-06-01 | 2018-06-01 | 2019-06-01 | 2020-06-01 |
| amount_reference_year | 2008 | … | 2014 | 2016 | 2017 | 2018 | 2019 |

金額の実績年は 2008〜2010・2012〜2014・2016〜2019 で、2015年の実績はどの年にも入りません。

## 産業中分類の内訳を持つ地域は限られる

内訳が入るのは市区町村と区の行だけです。都道府県・政令指定都市・東京特別区の行は製造業計（`industry_code = '00'`）しか持ちません。政令指定都市の内訳はその区の行にあります。事業所の少ない市町村も内訳が秘匿されていて入りません。

2020年で内訳を持つのは市区町村772・区198の計970地域です。その事業所数の合計は159,720で、全国181,876事業所の88%にあたります。内訳の無い市町村は929あり、事業所数の中央値は16です。

```sql
-- 豊田市のものづくりの中身（2020年調査。件数は2020年6月1日現在、金額は2019年実績）
SELECT industry_name, establishments, employees, shipment_value_10k_yen
FROM e_stat.manufacture.manufacturing_by_industry_and_city_annual
WHERE area_code = '23211' AND survey_year = 2020 AND industry_level = 2
ORDER BY establishments DESC
LIMIT 10;
```

政令指定都市を同じように引くと0行になります。区の行を足すか、製造業計の行を読みます。

```sql
-- 名古屋市の中身は区の行にある（2020年調査）
SELECT industry_name, SUM(establishments) AS establishments
FROM e_stat.manufacture.manufacturing_by_industry_and_city_annual
WHERE parent_area = '23100' AND survey_year = 2020 AND industry_level = 2
GROUP BY industry_name
ORDER BY establishments DESC
LIMIT 10;
```

## 粒度を混ぜると二重に数える

全国の行はありません。47都道府県の和が全国計に一致します（2008年の事業所数 263,061 は、同じ調査の産業編「従業者4人以上の事業所に関する統計」の全国計と同値です）。

| area_level | 内容 | 地域数（2020年） | 事業所数（2020年） |
|-----------|------|---------------:|-----------------:|
| prefecture | 都道府県 | 47 | 181,877 |
| municipality | 市・町村・東京特別区（13100） | 1,701 | 181,876 |
| ward | 政令指定都市の行政区・特別区 | 198 | 35,367 |

日本全域をちょうど1回覆うのは `prefecture` だけ、または `municipality` だけです。`ward` は `municipality` の内訳で、足すと二重に数えます。23区の合計にあたる東京特別区（13100）は `municipality` に置いています。

地域の名称は年で書き方が変わります。2012年までは政令指定都市の区が市名を含まず（`中央区`）、2013年以降は含みます（`札幌市中央区`）。年をまたぐ集計は名称ではなく `area_code` で束ねます。

`area_code` は[市区町村別 基本集計](../../census/mart/census_population_and_households_by_city_2020.fdl.md)や `soumu.code.municipalities` と同じ標準地域コード（5桁）です。全国地方公共団体コード（6桁）とは別体系なので、`lg_code` や `address_br` と結合するときは桁と体系を揃えます。

## 足せる項目と足せない項目

事業所数（`establishments`）と従業者数（`employees`）は欠測がなく、産業中分類24区分の和が製造業計に一致します。市区町村の和も都道府県に一致します（長野県の2020年だけ1事業所ぶんずれます）。

金額の項目（`cash_earnings_10k_yen` / `material_cost_10k_yen` / `shipment_value_10k_yen` / `gross_value_added_10k_yen`）は事業所が少ない区分を秘匿するため NULL が入り、値が入るのは全体の70%です。製造品出荷額等の中分類の和は製造業計の中央値で94%にとどまります。総数を出したいときは内訳を足さず、製造業計の行・都道府県の行をそのまま読みます。

```sql
-- 製造品出荷額等が多い市区町村（2019年実績 = 2020年調査。製造業計を読む）
SELECT area_code, area_name, establishments, shipment_value_10k_yen
FROM e_stat.manufacture.manufacturing_by_industry_and_city_annual
WHERE amount_reference_year = 2019 AND industry_code = '00' AND area_level = 'municipality'
ORDER BY shipment_value_10k_yen DESC NULLS LAST
LIMIT 10;
```

原典が「-」（該当数字なし）・「X」（秘匿）の区分は NULL になり、2つの意味は区別できません。その他収入額（`other_income_10k_yen`）と有形固定資産年末現在高（`tangible_fixed_assets_10k_yen`）は2014年までの統計表にしかなく、2017年以降は NULL です。粗付加価値額は負の値をとる行があります。

## 経済センサスとつなげるとき

[経済センサス‐活動調査](../../../docs/economic_census/index.md)の `economic_census.establishments_by_industry_and_city` とは母数が違います。あちらは全産業を産業大分類で見た2021年の断面で、事業所の規模を絞りません。こちらは製造業だけを産業中分類で見た毎年の系列で、従業者4人以上に限ります。同じ「製造業の事業所数」でも数え方が違うので、そのまま1本の時系列にはできません。

## 補足: 工業統計調査 市区町村別 産業中分類別の製造業統計（manufacture スキーマ）

工業統計調査 確報の「市区町村別、産業中分類別統計」です。従業者4人以上の事業所が対象で、
2008年から2020年までの10年分を収録しています。経済センサス‐活動調査が5年に1度の全産業の
断面なのに対し、こちらは製造業だけを毎年数えます。市区町村×産業中分類の製造品出荷額等が
毎年そろうのはこの調査だけです。

#### 産業中分類の内訳を持つ地域

2020年で内訳を持つのは市区町村772・区198の計970地域で、その事業所数の合計は159,720。
全国181,876事業所の88%にあたります。内訳の無い市町村は929で、事業所数の中央値は16です。
都道府県の産業別内訳は同じ調査の別の統計表（都道府県別、東京特別区・政令指定都市別の
産業中分類別統計）にあり、この表には入っていません。

#### 地域の粒度

日本全域をちょうど1回覆うのは prefecture だけ、または municipality だけです。ward は
municipality の内訳で、足すと二重に数えます。23区の合計にあたる東京特別区（13100）は
municipality に置いています。e-Stat のメタ情報では2013年以降これが区と同じ階層に入って
いるため、メタ情報の階層をそのまま使うと東京が丸ごと欠けます（2020年の全国計が
181,876 ではなく 174,426 になります）。

#### 足せる項目と足せない項目

事業所数と従業者数は欠測がなく、産業中分類24区分の和が製造業計に一致します（内訳を持つ
9,646の地域×年すべてで不一致0）。市区町村の和も都道府県に一致します（470の都道府県×年の
うち469。長野県の2020年だけ都道府県が4,767事業所・202,222人、市区町村の和が4,766事業所・
202,218人で、1事業所ぶんずれます）。政令指定都市の区の和はその市に全204組で一致します。

## 補足: manufacture.manufacturing_by_industry_and_city_annual

工業統計調査 確報の「市区町村別、産業中分類別統計」から、都道府県・市区町村・政令指定都市の区ごとの事業所数・従業者数・製造品出荷額等を産業中分類別に集めた表。
1地域につき 製造業計 + 産業中分類24区分の縦持ちで、地域は年により1,944〜2,005。
2007年以前は取り込んでいない。
都道府県の行と、政令指定都市・東京特別区の行は製造業計しか持たない（政令指定都市の内訳は区の行にある）。
足し算が成り立つのは件数の項目だけ。
金額の項目（現金給与総額・原材料使用額等・製造品出荷額等・粗付加価値額）は事業所が少ない区分を秘匿するため NULL が入り、値が入るのは全体の70%。
東京の特別区は、23区の合計にあたる東京特別区（13100）を市区町村と同じ粒度に置き、23区をその内訳（ward）にしている。
同じ「製造業の事業所数」でも母数が違う。

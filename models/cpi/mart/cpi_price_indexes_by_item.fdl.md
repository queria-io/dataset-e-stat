---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: cpi.price_indexes_by_item
title:
  ja: 品目別価格指数（2020年基準）
  en: Price indexes by item (2020 base)
description:
  ja: |-
    消費者物価指数（2020年基準）の品目別の指数を、全国・地域・都市階級別に月次・年次で持つテーブルです。

    - 指数は地域ごとに 2020年 = 100 にしているので、地域どうしで水準を比べられません
    - 表章（tab）に指数と変化率が並んでいます
    - 2025年基準の指数は price_indexes_by_item_2025_base にあります
  en: |-
    The indexes by item of the Consumer Price Index (2020 base) for the nation, regions, and city size classes, monthly and annually.

    - The index is set to 2020 = 100 for each region, so you cannot compare levels between regions.
    - The indexes and the rates of change are in the tab (table display) column.
    - The 2025-base indexes are in price_indexes_by_item_2025_base.
topics:
  - e-stat
  - 消費者物価指数
  - 物価
  - CPI
primary_key: [tab, item_code, area_code, time]
sources:
  - id: database-0003427113
    url: https://www.e-stat.go.jp/stat-search/database?statdisp_id=0003427113
columns:
  - name: tab
    title:
      ja: 表章項目コード
      en: Tabulated item code
    description:
      ja: 表章項目コード。1=指数、2=前月比・前年比・前年度比、3=前年同月比。3表章が同じ列に縦に積まれているので、tab で絞らないと指数と変化率が混ざる
      en: Tabulated item code. 1=index, 2=change from previous month, previous year or previous fiscal year, 3=change from the same month of the previous year. The 3 tabulated items are stacked vertically in the same column, so indices and rates of change are mixed unless filtered by tab
    dimension: categorical
  - name: tab_name
    title:
      ja: 表章項目名（指数／前月比・前年比・前年度比／前年同月比）
      en: Tabulated item name (index / month-on-month, year-on-year, fiscal year-on-year change / change from same month of previous year)
    description:
      ja: tab に対応する表章項目名（指数／前月比・前年比・前年度比／前年同月比）
      en: Tabulated item name corresponding to tab (index / month-on-month, year-on-year, fiscal year-on-year change / change from the same month of the previous year)
    dimension: categorical
  - name: item_code
    title:
      ja: 品目コード
      en: Item code
    description:
      ja: 品目コード（4桁）。0001=総合、0002〜が10大費目から個別品目までの790区分。総合・費目・品目が同じ列に混在するため、item_code を絞らずに集計すると重複する
      en: Item code (4 digits). 0001=all items, 0002 onward are 790 categories from the 10 major expense groups down to individual items. The all-items index, expense groups, and items are mixed in one column, so aggregating without filtering item_code double-counts
    dimension: categorical
  - name: item_name
    title:
      ja: 品目名
      en: Item name
    description:
      ja: item_code に対応する品目名。「0001 総合」のようにコードが前置される
      en: Item name corresponding to item_code. The code is prefixed, as in "0001 総合" (all items)
    dimension: categorical
  - name: area_code
    title:
      ja: 地域コード
      en: Area code
    description:
      ja: 地域コード（5桁）。00000=全国、00012〜00021=都市階級（大都市・中都市・小都市Ａ・小都市Ｂ／町村）、00042〜00057=地方、01A01 形式が県庁所在市・政令市。標準地域コードとは別体系で、市の標準地域コードは area_name の先頭に付いている。全国・都市階級・地方・市が同じ列に混在するので、area_code を絞らずに集計すると重複する
      en: Area code (5 digits). 00000=nationwide, 00012~00021=city classes (large cities, medium cities, small cities A, small cities B/towns and villages), 00042~00057=regions, the 01A01 format is prefectural capitals and designated cities. A scheme separate from the standard area code; the city's standard area code is prefixed to area_name. Nationwide, city classes, regions, and cities are mixed in one column, so aggregating without filtering area_code double-counts
  - name: area_name
    title:
      ja: 地域名
      en: Area name
    description:
      ja: area_code に対応する地域名。全国・都市階級・地方は名称のみ（全国、大都市、北海道地方）、市は「01100 札幌市」のように5桁の標準地域コードが前置される。東京は「13100 東京都区部」で、特別区をまとめた1行
      en: Area name corresponding to area_code. Nationwide, city classes and regions are names only ("全国" (nationwide), "大都市" (major cities), "北海道地方" (Hokkaido region)); cities are prefixed with the 5-digit standard area code, as in "01100 札幌市" (Sapporo City). Tokyo is "13100 東京都区部" (Ku-area of Tokyo), one row combining the special wards
  - name: time
    title:
      ja: 時間軸コード
      en: Time axis code
    description:
      ja: 時間軸コード。月次と年次・年度次が同じ列に混在するので、粒度を統一するにはこのコードか time_name で絞る
      en: Time axis code. Monthly, annual and fiscal-year values are mixed in the same column, so filter by this code or time_name to unify granularity
  - name: time_name
    title:
      ja: 時間軸名
      en: Time axis name
    description:
      ja: 時間軸の名称。「2020年」（年次）と「2020年6月」（月次）が混在する。収録は1970年〜2026年6月
      en: Name of the time axis. "2020年" (annual) and "2020年6月" (monthly) are mixed. Coverage is 1970 to June 2026
  - name: year
    title:
      ja: 年
      en: Year
    description:
      ja: time_name から抽出した西暦4桁。月次の行も年だけになるので、月まで必要なら time_name を使う
      en: 4-digit Western year extracted from time_name. Monthly rows also have only the year, so use time_name if the month is needed
  - name: unit
    title:
      ja: 単位
      en: Unit
    description:
      ja: 単位。tab=2/3（変化率）は「%」、tab=1（指数）は指数なので空
      en: Unit. "%" for tab=2/3 (rate of change); empty for tab=1 (index) because it is an index
  - name: value
    title:
      ja: 統計値
      en: Statistical value
    description:
      ja: 統計値。tab=1 は2020年=100 とする指数、tab=2/3 は変化率（%）。元データが非数値だった場合は NULL
      en: Statistical value. tab=1 is an index with 2020=100, and tab=2/3 is the rate of change (%). NULL if the source data was non-numeric
metrics:
  - name: consumer_price_index
    expr: "avg(value) filter (where tab = '1' and time_name like '%月')"
  - name: consumer_price_index_change
    expr: "avg(value) filter (where tab = '3' and time_name like '%月')"
annotations:
  queria:
    metrics:
      consumer_price_index:
        title: {ja: 消費者物価指数（月次）, en: Consumer price index (monthly)}
        aliases: [CPI, 物価指数, 物価]
        unit: {ja: 2020年=100, en: 2020 = 100}
        time: {column: time, label: time_name}
        by:
          - {column: area_code, label: area_name}
          - {column: item_code, label: item_name}
        default: {area_code: "00000", item_code: "0001"}
        chart: [trend]
        caveats:
          ja: 月次の総合指数です。品目を指定しないときは「総合」の値です。
          en: Monthly index. The value for all items is shown when no item is given.
      consumer_price_index_change:
        title: {ja: 消費者物価指数（前年同月比）, en: Consumer price index (year-on-year change)}
        aliases: [物価上昇率, インフレ率, inflation]
        unit: {ja: "%", en: "%"}
        time: {column: time, label: time_name}
        by:
          - {column: area_code, label: area_name}
          - {column: item_code, label: item_name}
        default: {area_code: "00000", item_code: "0001"}
        chart: [trend]
        caveats:
          ja: 月次の前年同月比です。品目を指定しないときは「総合」の値です。
          en: Monthly change from the same month of the previous year. The value for all items is shown when no item is given.
---
# 消費者物価指数（price_indexes_by_item）

消費者物価指数（2020年基準）です。品目別の価格指数を全国・地域・都市階級別に月次／年次で収録します。テーブルは `e_stat.cpi.price_indexes_by_item`。

出典: [総務省統計局 消費者物価指数（2020年基準）](https://www.e-stat.go.jp/stat-search/database?statdisp_id=0003427113)

2025年を100とする指数は [`price_indexes_by_item_2025_base`](cpi_price_indexes_by_item_2025_base.fdl.md) にあります。

## 列の使い方

年次データだけを取りたいときは `time_name LIKE '____年'`、月次は `time_name LIKE '%月'` で絞り込みます。

## 全国・総合指数の年次推移

```sql
SELECT year, value
FROM e_stat.cpi.price_indexes_by_item
WHERE tab = '1' AND item_code = '0001' AND area_name = '全国'
  AND time_name LIKE '____年'
ORDER BY year
```

## 品目を探す

```sql
SELECT DISTINCT item_code, item_name
FROM e_stat.cpi.price_indexes_by_item
WHERE item_name LIKE '%米%'
ORDER BY item_code
LIMIT 20
```

## 特定品目の月次推移（直近）

米類（`0004`）の直近12か月の指数を取り出します。

```sql
SELECT time_name, value
FROM e_stat.cpi.price_indexes_by_item
WHERE tab = '1' AND item_code = '0004' AND area_name = '全国'
  AND time_name LIKE '%月'
ORDER BY time DESC
LIMIT 12
```

## 補足: cpi.price_indexes_by_item

品目別価格指数を全国・地域・都市階級別の月次／年次で収録。
指数は地域ごとに 2020年 = 100 に揃えてあるため、地域間で水準を比べても意味を持たない。
比較できるのは同じ地域の時間変化か、tab=2/3 の変化率。
表章（tab）は「指数」「前月比・前年比・前年度比」「前年同月比」の3種類を含む。
品目（item_code）は総合・10大費目から個別品目までの790区分。
地域（area_code）は全国・都市階級・地方・都道府県庁所在市など67区分。

---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: cpi.price_indexes_by_item_2025_base
title:
  ja: 品目別価格指数（2025年基準）
  en: Price indexes by item (2025 base)
description:
  ja: |-
    消費者物価指数（2025年基準）の品目別の指数と変化率を、全国・地域・都市階級・都市別に月次・年次・年度で持つテーブルです。

    - 指数は地域ごとに 2025年 = 100 にしているので、地域どうしで水準を比べられません
    - 2024年までの変化率と2025年の前年比・前年同月比などは旧基準で公表された値なので、この表の指数から計算した値と一致しないことがあります
    - 最新の月と年は東京都区部の値だけのことがあります
  en: |-
    The indexes and rates of change by item of the Consumer Price Index (2025 base) for the nation, regions, city size classes, and cities, by month, year, and fiscal year.

    - The index is set to 2025 = 100 for each region, so you cannot compare levels between regions.
    - Rates of change up to 2024, and the 2025 changes from the previous year and from the same month of the previous year, are the values published under the earlier bases, so they may differ from values calculated from the indexes in this table.
    - The latest month and year may contain only the figures for the Ku-area of Tokyo.
topics:
  - e-stat
  - 消費者物価指数
  - 物価
  - CPI
sources:
  - id: database-0004052037
    url: https://www.e-stat.go.jp/stat-search/database?statdisp_id=0004052037
columns:
  - name: tab
    title:
      ja: 表章項目コード
      en: Tabulated item code
    description:
      ja: 1=指数、2=前月比・前年比・前年度比、3=前年同月比。同じ列に指数と変化率があるので、tab で絞って使う
      en: 1=index, 2=change from the previous month, year or fiscal year, 3=change from the same month of the previous year. Indexes and rates of change share one column, so filter by tab
    dimension: categorical
  - name: tab_name
    title:
      ja: 表章項目名
      en: Tabulated item name
    description:
      ja: tab に対応する名前（指数、前月比・前年比・前年度比、前年同月比）
      en: Name corresponding to tab (index; change from the previous month, year or fiscal year; change from the same month of the previous year)
    dimension: categorical
  - name: item_code
    title:
      ja: 品目コード
      en: Item code
    description:
      ja: 4桁。0001=総合。総合・費目・品目が同じ列にある。2020年基準の表とは、品目の構成と一部の名前が違う
      en: 4 digits. 0001=all items. The all-items index, expense groups and items share one column. The set of items and some item names differ from the 2020-base table
    dimension: categorical
  - name: item_name
    title:
      ja: 品目名
      en: Item name
    description:
      ja: item_code に対応する名前。「0001 総合」のようにコードが先頭に付く
      en: Name corresponding to item_code. The code is prefixed, as in "0001 総合" (all items)
    dimension: categorical
  - name: area_code
    title:
      ja: 地域コード
      en: Area code
    description:
      ja: 5桁。00000=全国、00012〜00021=都市階級、00042〜00057=地方。市は標準地域コード（01100=札幌市）、13100 は東京都区部
      en: 5 digits. 00000=nationwide, 00012 to 00021=city size classes, 00042 to 00057=regions. Cities use the standard area code (01100=Sapporo), and 13100 is the Ku-area of Tokyo
  - name: area_name
    title:
      ja: 地域名
      en: Area name
    description:
      ja: area_code に対応する名前。市は「01100 札幌市」のようにコードが先頭に付き、全国・都市階級・地方は名前だけ
      en: Name corresponding to area_code. Cities have the code as a prefix, as in "01100 札幌市" (Sapporo); the nation, city size classes and regions have only the name
  - name: time
    title:
      ja: 時間軸コード
      en: Time axis code
    description:
      ja: 10桁。先頭4桁が年。月次・年次・年度が同じ列にあるので、time_name の末尾で絞る
      en: 10 digits starting with the year. Months, years and fiscal years share one column, so filter by the ending of time_name
  - name: time_name
    title:
      ja: 時間軸名
      en: Time axis name
    description:
      ja: 「2026年11月」（月次）、「2025年」（年次）、「2025年度」（年度）の形
      en: In the form "2026年11月" (month), "2025年" (year) or "2025年度" (fiscal year)
  - name: year
    title:
      ja: 年
      en: Year
    description:
      ja: time_name の西暦4桁。月次の行も年だけになる
      en: The 4-digit year in time_name. Monthly rows also have only the year
  - name: unit
    title:
      ja: 単位
      en: Unit
    description:
      ja: 変化率（tab=2・3）は「%」、指数（tab=1）は NULL
      en: Percent sign for rates of change (tab=2 and 3); NULL for indexes (tab=1)
  - name: value
    title:
      ja: 統計値
      en: Statistical value
    description:
      ja: tab=1 は 2025年=100 の指数、tab=2・3 は変化率（%）
      en: An index with 2025=100 for tab=1, and a rate of change (%) for tab=2 and 3
metrics:
  - name: consumer_price_index
    expr: "avg(value) filter (where tab = '1' and time_name like '%月')"
  - name: consumer_price_index_change
    expr: "avg(value) filter (where tab = '3' and time_name like '%月')"
annotations:
  queria:
    metrics:
      consumer_price_index:
        title: {ja: 消費者物価指数（月次、2025年基準）, en: "Consumer price index (monthly, 2025 base)"}
        aliases: [CPI, 物価指数, 物価]
        unit: {ja: 2025年=100, en: 2025 = 100}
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
        title: {ja: 消費者物価指数（前年同月比、2025年基準）, en: "Consumer price index (year-on-year change, 2025 base)"}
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
# 消費者物価指数 2025年基準（price_indexes_by_item_2025_base）

消費者物価指数（2025年基準）です。品目別の価格指数と変化率を、全国・地域・都市階級・都市別に月次・年次・年度で収録します。テーブルは `e_stat.cpi.price_indexes_by_item_2025_base`。

出典: [総務省統計局 消費者物価指数（2025年基準）](https://www.e-stat.go.jp/stat-search/database?statdisp_id=0004052037)

## 列の使い方

- 表章（`tab`）は `1`=指数、`2`=前月比・前年比・前年度比、`3`=前年同月比です。
- 月次は `time_name LIKE '%月'`、年次は `time_name LIKE '____年'`、年度は `time_name LIKE '%年度'` で絞り込みます。
- 最新の月と年は東京都区部（`13100`）の値だけのことがあります。最新の値を選ぶときは、先に地域を絞ります。

## 全国・総合の指数と前年同月比（直近12か月）

```sql
SELECT
    time_name,
    max(value) FILTER (WHERE tab = '1') AS price_index,
    max(value) FILTER (WHERE tab = '3') AS year_on_year_percent
FROM e_stat.cpi.price_indexes_by_item_2025_base
WHERE item_code = '0001' AND area_code = '00000' AND time_name LIKE '%月'
GROUP BY time, time_name
ORDER BY time DESC
LIMIT 12
```

## 都市別の前年同月比（生鮮食品を除く総合）

市の `area_code` は標準地域コードなので、`soumu.code.municipalities` などと結合できます。東京都区部の `13100` は特別区をまとめた1行です。

```sql
SELECT area_code, area_name, value
FROM e_stat.cpi.price_indexes_by_item_2025_base
WHERE tab = '3' AND item_code = '0161' AND time_name = '2026年11月'
  AND area_code >= '01000'
ORDER BY value DESC
```

## 過去の指数と変化率

2025年より前の指数は、過去の基準の指数を 2025年 = 100 に換算した接続指数です。変化率は接続指数から計算し直さず、各基準で公表された値をそのまま使っています。2025年の変化率も、前年比・前年度比・前年同月比・1月の前月比などは2020年基準の値です（[統計局の説明](https://www.stat.go.jp/data/cpi/2025/sokyu.html)）。このため、2025年までの変化率は、この表の指数から計算した値と一致しないことがあります。

## 2020年基準の表との違い

2020年基準の指数は [`price_indexes_by_item`](cpi_price_indexes_by_item.fdl.md) にあります。2つの表の指数は基準の年が違うので、つなげて比べられません。

- 品目: 塩さば・グミ・プロテインパウダーなどが加わり、ネクタイ・ビデオソフトレンタル料・振込手数料などがなくなりました。`item_code` が同じでも名前が変わった品目があります（`1952` はノンアルコールビールから炭酸飲料Ｃ）。加わった品目の指数は2025年からです。
- 地域: 2020年基準の市の `area_code` は `01A01`（札幌市）の形で、2025年基準は標準地域コードの `01100` です。`area_name` はどちらも「01100 札幌市」です。

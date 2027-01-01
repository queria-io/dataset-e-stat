---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: service_industry.sales_by_industry_monthly
title:
  ja: 事業活動の産業別売上高（全国・月次）
  en: Sales by industry of business activity (Japan, monthly)
description:
  ja: |-
    1行は全国の1調査月・1産業区分の売上（収入）金額です。総務省統計局「サービス産業動態統計調査結果」の時系列第1表から、2025年1月以降の税込の実額（百万円）を Queria が加工しました。

    原典にある2013年1月〜2024年12月の値は、旧「サービス産業動向調査」を標本交替などに合わせて接続した調整値です。このテーブルの収録範囲は現行調査の開始月以降です。速報は確報や訂正の公表に合わせて置き換わります。

    合計（00000）はサービス産業計（01000）とその他（20000）を含みます。階層3・4はサービス産業計の内訳で、その他を含みません。階層5の08011・08012は08010の一部です。丸めや標本交替時の産業別の遡及調整により、内訳がすべて掲載されている場合も、その合計と上位区分の値に差が出ます。
  en: |-
    Nationwide sales (income) by survey month and industry of business activity, from time series table 1 of the Statistics Bureau of Japan's Monthly Business Survey of Services. Figures are in millions of yen, including consumption tax, from January 2025 onward. Processed by Queria.

    The source provides linked values for January 2013 through December 2024, adjusted from the previous Monthly Survey on Service Industries. This table covers the current survey from its first month. Preliminary figures are replaced as final or corrected results are published.

    The grand total (00000) covers the service industry total (01000) and other activities (20000). Levels 3 and 4 break down the service industry total. Level 5 contains two selected components of 08010. Rounding and industry-specific adjustments when samples rotate can cause discrepancies between a parent figure and the sum of its complete breakdown.
topics:
  - e-stat
  - サービス産業動態統計調査
  - 売上高
  - 産業分類
  - 月次
sources:
  - id: dbview-0004024060
    url: https://www.e-stat.go.jp/dbview?sid=0004024060
  - id: service-industry-methodology
    url: https://www.stat.go.jp/data/mbss/yougo.html
primary_key: [month, industry_code]
columns:
  - name: industry_code
    title:
      ja: 産業区分コード
      en: Industry category code
    description:
      ja: この統計表の5桁の分類コード。00000は合計、01000はサービス産業計、20000は調査対象の企業等によるサービス産業以外の事業活動など。日本標準産業分類のコードとは別体系
      en: 5-digit classification code of this statistical table. 00000 is the total, 01000 is the service industry total, 20000 is business activities other than service industries by the surveyed enterprises, etc. A system separate from the Japan Standard Industrial Classification codes
    dimension: categorical
  - name: industry_name
    title:
      ja: 産業区分名
      en: Industry category name
    description:
      ja: e-Stat の区分名。集約された中分類や調査対象に関する注記を含む
      en: e-Stat category name. Includes notes on aggregated medium categories and survey targets
    dimension: categorical
  - name: industry_level
    title:
      ja: 産業区分の階層
      en: Industry category level
    description:
      ja: 1は合計、2はサービス産業計とその他、3は大分類、4は中分類相当、5は08010の一部
      en: 1 is total, 2 is service industry total and other, 3 is major division, 4 is equivalent to major group, 5 is part of 08010
    dimension: categorical
  - name: parent_industry_code
    title:
      ja: 上位の産業区分コード
      en: Parent industry classification code
    description:
      ja: 原典で指定された直上の区分のコード。合計は NULL
      en: Code of the immediately higher category specified in the source. NULL for totals
  - name: time
    title:
      ja: e-Stat の時間軸コード
      en: e-Stat time axis code
    description:
      ja: 速報の YYYY90MMMM は確報で YYYY00MMMM に変わる。月単位で結合する場合は month を使う
      en: YYYY90MMMM of preliminary figures changes to YYYY00MMMM in the final figures. Use month when joining by month
  - name: month
    title:
      ja: 調査月
      en: Survey month
    description:
      ja: 暦月の初日。industry_code と合わせて行を特定する
      en: First day of the calendar month. Identifies a row together with industry_code
    dimension: time
  - name: is_preliminary
    title:
      ja: 速報値
      en: Preliminary figure
    description:
      ja: e-Stat の時間軸で速報（p）とされた月は true、確報は false
      en: true for months marked preliminary (p) on the e-Stat time axis, false for final figures
  - name: sales_million_yen
    title:
      ja: 売上（収入）金額
      en: Sales (revenue) amount
    description:
      ja: 消費税込みの売上（収入）金額（百万円）。2025年1月以降の公表値
      en: Sales (revenue) amount including consumption tax (million yen). Published values from January 2025
---
# サービス産業の月次売上高

総務省統計局「サービス産業動態統計調査結果」の時系列第1表から、全国の事業活動別売上（収入）金額を収録しています。単位は消費税込みの百万円です。対象は現行調査が始まった2025年1月以降です。 [原表](https://www.e-stat.go.jp/dbview?sid=0004024060)

サービス産業計と宿泊業の月ごとの売上を比較する例です。

```sql
SELECT month, industry_name, sales_million_yen, is_preliminary
FROM e_stat.service_industry.sales_by_industry_monthly
WHERE industry_code IN ('01000', '06010')
ORDER BY month, industry_code;
```

## 集計するときの注意

- 合計（`00000`）はサービス産業計（`01000`）とその他（`20000`）を含みます。その他には、調査対象企業等によるサービス産業以外の事業活動などが入ります。大分類を比較するには `industry_level = 3`、中分類相当を比較するには `industry_level = 4` で絞ります。どちらもサービス産業計の内訳です。
- 「その他の教育，学習支援業」（`08010`）の内数として `08011` と `08012` が掲載されています。2025年1月の原表では、親区分は320,018百万円、2つの内数の和は255,662百万円です。親区分全体の値には `08010` を使います。
- 金額は百万円未満を四捨五入しています。標本交替時の調整は産業ごとに行うため、過去の値が修正され、上位区分と内訳の和に差が出ることがあります。時系列の比較では公表時点と調査範囲を確認してください。 [統計局の利用上の注意](https://www.stat.go.jp/data/mbss/yougo.html)

速報が確報に変わると原典の `time` も変わります。行を特定するときは、調査月の初日を表す `month`（DATE）と `industry_code` を使います。

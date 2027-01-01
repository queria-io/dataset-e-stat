---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: commerce.sales_by_business_monthly
title:
  ja: 業種別の商業販売額（月次）
  en: Commercial sales by industry (monthly)
description:
  ja: |-
    経済産業省 商業動態統計調査の業種別商業販売額と前年同月比を、月ごと・業種ごとに持つテーブルです。1980年1月から最新の公表月まで収録しています。

    - 商業計・卸売業計・小売業計と各業種が同じ列に並ぶので、business_level で絞ってから合計してください
    - 原典の注のとおり、分類の改訂や水準の調整で時系列に断層がある月があります（2020年3月、2025年1月など）
  en: |-
    The commercial sales and year-on-year changes by industry from the Current Survey of Commerce of the Ministry of Economy, Trade and Industry, by month and industry. It covers January 1980 through the latest published month.

    - Totals for commerce, wholesale, and retail are in the same column as the individual industries, so filter by business_level before you sum.
    - As the source notes, the time series has breaks in some months because of classification revisions and level adjustments (March 2020 and January 2025, for example).
topics:
  - e-stat
  - 商業動態統計
  - 経済産業省
  - 商業販売額
  - 卸売
  - 小売
  - 月次
primary_key: [time, business_order]
sources: [files-00550030]
columns:
  - name: time
    title:
      ja: 時間軸コード
      en: Time axis code
    description:
      ja: 時間軸コード（YYYY00MMMM。2026000808 = 2026年8月）
      en: Time axis code (YYYY00MMMM. 2026000808 = August 2026)
  - name: year
    title:
      ja: 年
      en: Year
    description:
      ja: 暦年（西暦4桁）
      en: Calendar year (4-digit Western year)
  - name: month
    title:
      ja: 月
      en: Month
    description:
      ja: 月（1〜12）
      en: Month (1 to 12)
  - name: business_order
    title:
      ja: 業種の並び
      en: Industry order
    description:
      ja: 原典の列の並び（0 から）。段（business_level）はこの並びで決めている
      en: Order of columns in the source (from 0). The level (business_level) is determined by this order
  - name: business
    title:
      ja: 業種
      en: Industry
    description:
      ja: 業種名（商業計、卸売業計、各種商品卸売業 など31区分）
      en: Industry name (31 categories such as total commerce, total wholesale trade and general merchandise wholesale)
  - name: business_en
    title:
      ja: 業種（英語）
      en: Industry (English)
    description:
      ja: 原典の英語の業種名
      en: English industry name in the source
  - name: business_level
    title:
      ja: 業種の段
      en: Industry level
    description:
      ja: total=商業計、sector=卸売業計・小売業計、business=各業種、sub_business=機械器具卸売業の内訳（産業機械器具・自動車・電気機械器具・その他）、reference=小売業の一部をまとめた参考の計。段の違う行が同じ列に並ぶので、段で絞ってから合計する
      en: total=commerce total, sector=wholesale trade total / retail trade total, business=each industry, sub_business=breakdown of machinery and equipment wholesale (industrial machinery and equipment, motor vehicles, electrical machinery and equipment, other), reference=reference total combining part of retail trade. Rows of different levels sit in the same column, so filter by level before summing
  - name: sector
    title:
      ja: 卸売・小売
      en: Wholesale and retail
    description:
      ja: 卸売業 または 小売業。商業計・卸売業計・小売業計の行は NULL
      en: '"卸売業" (wholesale) or "小売業" (retail). NULL for the rows "商業計" (commerce total), "卸売業計" (wholesale total) and "小売業計" (retail total)'
  - name: sales_billion_yen
    title:
      ja: 販売額
      en: Sales value
    description:
      ja: 販売額（10億円）。原典の「***」（集計に必要なデータが無い）と「X」（秘匿）は NULL
      en: Sales (billion yen). "***" (data needed for aggregation is unavailable) and "X" (suppressed) in the original are NULL
  - name: year_over_year_index
    title:
      ja: 前年同月比
      en: Year-on-year change for the same month
    description:
      ja: 販売額の前年同月比。前年同月を100とした値（101.1 = 1.1%増）
      en: Year-on-year ratio of sales against the same month of the previous year. Value with the same month of the previous year as 100 (101.1 = 1.1% increase)
  - name: source_sha256
    title:
      ja: 元のファイル
      en: Source file
    description:
      ja: この行を作った Excel ファイルの sha256。source_files の sha256 と結合すると、取得した URL と日時を確認できる
      en: sha256 of the Excel file that produced this row. Joining with sha256 in source_files gives the URL and date and time of retrieval
---
# 商業動態統計調査 業種別の商業販売額（月次）

| テーブル | 内容 | 主なカラム |
|---------|------|-----------|
| sales_by_business_monthly | 業種別の商業販売額（10億円）と前年同月比（前年同月=100）。1980年1月〜 | time / year / month / business / business_level / sector / sales_billion_yen / year_over_year_index |
| source_files | 取得したファイルの一覧。1 行が 1 つのファイル | source_url / page_url / sha256 / bytes / retrieved_at |

経済産業省の商業動態統計調査のうち、業種別商業販売額の時系列です。毎月の公表で過去の月も直るので、
毎日の更新で全期間を取り直して置き換えます。

## 業種の段

商業計・卸売業計・小売業計と各業種が同じ列に並びます。`business_level` で絞ってから合計します。
商業計 = 卸売業計 + 小売業計、卸売業計 = 卸売の各業種（business）の和です。機械器具卸売業の内訳
（産業機械器具・自動車・電気機械器具・その他）は `sub_business` です。

小売業計は、2010年7月からは小売の各業種の和に一致します。それより前は医薬品・化粧品小売業などが
空欄で、自動車・機械器具・燃料・医薬品化粧品・その他の小売業の合計は参考１の行（`reference`）にあります。

```sql
-- 小売の業種別の販売額（2026年8月）
SELECT business, sales_billion_yen, year_over_year_index
FROM e_stat.commerce.sales_by_business_monthly
WHERE time = '2026000808' AND sector = '小売業' AND business_level = 'business'
ORDER BY sales_billion_yen DESC;
```

## 時系列の断層

原典の注のとおり、分類の改訂や調査の見直しで販売額の水準が途中で変わっている月があります
（1998年4月、1999年4月、2015年7月、2020年3月、2025年1月など）。前年同月比は原典が断層を調整して
出している値なので、長い期間の伸びを見るときは前年同月比を使います。

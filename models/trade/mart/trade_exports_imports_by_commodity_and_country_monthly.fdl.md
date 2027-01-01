---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: trade.exports_imports_by_commodity_and_country_monthly
title:
  ja: 品目別・国別の輸出入（月次）
  en: Exports and imports by commodity and country (monthly)
description:
  ja: |-
    財務省 普通貿易統計の品別国別表（全国分）を、輸出入・年・月・統計品目番号（9桁）・国ごとに縦に持つテーブルです。1988年からの数量と金額（千円）を収録しています。

    - 数量も金額も0の月は行にしていません
    - 数量の単位は品目ごとに違うので、品目をまたいで数量を合計しないでください
    - 新しい年の値は確報・速報で、毎日の更新で置き換わります
  en: |-
    The commodity-by-country tables (national total) of the Ministry of Finance's Trade Statistics, in long format by export or import, year, month, statistical item number (9 digits), and country. It has quantity and value (in thousands of yen) since 1988.

    - Months where both quantity and value are 0 are not included as rows.
    - The unit of quantity differs by item, so do not sum quantities across items.
    - Values for recent years are final or preliminary figures and are replaced by the daily update.
topics:
  - e-stat
  - 貿易統計
  - 財務省
  - 税関
  - 輸出
  - 輸入
  - HS コード
  - 品目
  - 国別
primary_key: [flow, year, month, hs_code, country_code]
sources:
  - id: files-00350300
    url: https://www.e-stat.go.jp/stat-search/files?toukei=00350300
columns:
  - name: flow
    title:
      ja: 輸出入
      en: Export/import
    description:
      ja: export=輸出、import=輸入
      en: export=exports, import=imports
  - name: flow_name
    title:
      ja: 輸出入名
      en: Export/import name
    description:
      ja: 輸出 または 輸入
      en: Export or import
  - name: year
    title:
      ja: 年
      en: Year
    description:
      ja: 暦年（西暦4桁）。1988年から
      en: Calendar year (4-digit Western year). From 1988
  - name: month
    title:
      ja: 月
      en: Month
    description:
      ja: 月（1〜12）
      en: Month (1 to 12)
  - name: hs_code
    title:
      ja: 統計品目番号
      en: Statistical item number
    description:
      ja: 輸出入統計品目表の統計品目番号（9桁）。先頭6桁が HS コード。輸出と輸入で品目表が別なので、同じ番号でも中身が違うことがある。年によって品目の新設・統合がある。「03XXXXXXA」のように X を含む番号は、原典が個別の品目を出さずにまとめた行
      en: Statistical commodity number (9 digits) of the statistical commodity classification for exports and imports. The first 6 digits are the HS code. Export and import have separate classifications, so the same number may have different contents. Commodity items are newly established or merged depending on the year. Numbers containing X, such as "03XXXXXXA", are rows where the original combined items without giving individual ones
  - name: hs2
    title:
      ja: 類
      en: Class
    description:
      ja: 統計品目番号の先頭2桁（類）
      en: First 2 digits of the statistical commodity code (chapter)
  - name: hs4
    title:
      ja: 項
      en: Paragraph
    description:
      ja: 統計品目番号の先頭4桁（項）
      en: First 4 digits of the statistical commodity code (heading)
  - name: hs6
    title:
      ja: 号
      en: Item (go)
    description:
      ja: 統計品目番号の先頭6桁（HS の号）
      en: First 6 digits of the statistical commodity code (HS subheading)
  - name: country_code
    title:
      ja: 国名コード
      en: Country name code
    description:
      ja: 貿易統計の国名コード（3桁）。103=大韓民国、105=中華人民共和国、304=アメリカ合衆国 など
      en: Country name code in trade statistics (3 digits). 103=Republic of Korea, 105=People's Republic of China, 304=United States of America, etc.
  - name: country_name
    title:
      ja: 国名
      en: Country name
    description:
      ja: country_code に対応する国名。データベースの品別国別表の地域軸から取った。同じコードの名前が年で変わったものは新しい名前
      en: Country name corresponding to country_code. Taken from the area axis of the database's commodity-by-country tables. Where the name for the same code changed over the years, the newer name is used
  - name: unit1
    title:
      ja: 第1数量の単位
      en: Unit of quantity 1
    description:
      ja: 第1数量（quantity1）の単位（NO=個数、SM=平方メートル、DZ=ダース など）。第1数量の無い品目は NULL（2025〜2026年の行の約7割）
      en: Unit of the first quantity (quantity1) (NO=number of items, SM=square meters, DZ=dozens, etc.). NULL for items without a first quantity (about 70% of 2025-2026 rows)
  - name: unit2
    title:
      ja: 第2数量の単位
      en: Unit of quantity 2
    description:
      ja: 第2数量（quantity2）の単位（KG=キログラム、MT=メートルトン、NO=個数、L=リットル など）。ほとんどの品目は KG
      en: Unit of the second quantity (quantity2) (KG=kilograms, MT=metric tons, NO=number of items, L=liters, etc.). KG for most items
  - name: quantity1
    title:
      ja: 第1数量
      en: Quantity 1
    description:
      ja: 第1数量。単位は unit1。品目によって単位が違うので、品目をまたいで足さない
      en: First quantity. The unit is unit1. Units differ by commodity item, so do not add across items
  - name: quantity2
    title:
      ja: 第2数量
      en: Quantity 2
    description:
      ja: 第2数量。単位は unit2
      en: Second quantity. The unit is unit2
  - name: value_thousand_yen
    title:
      ja: 金額
      en: Amount
    description:
      ja: 金額（千円）。輸出は FOB、輸入は CIF の価格
      en: Amount (thousand yen). Exports are FOB and imports are CIF prices
  - name: release
    title:
      ja: 公表の段階
      en: Stage of publication
    description:
      ja: その行を取ったファイルの公表の段階（確定・確々報・確報・輸入9桁速報 など）。新しい年の値は確報や速報で、後で直ることがある
      en: Publication stage of the file from which the row was taken (final, revised-revised preliminary, revised preliminary, import 9-digit preliminary, etc.). Values of recent years are revised preliminary or preliminary and may be corrected later
  - name: source_sha256
    title:
      ja: 元のファイル
      en: Source file
    description:
      ja: この行を作った CSV ファイルの sha256。source_files の sha256 と結合すると、取得した URL と日時を確認できる。過去の年の行（2024年まで）は取得の記録が無いので NULL
      en: sha256 of the CSV file that produced this row. Joining with sha256 in source_files gives the URL and date and time of retrieval. Rows of past years (through 2024) are NULL because there is no retrieval record
---
# 普通貿易統計 品目別・国別の輸出入（月次）

| テーブル | 内容 | 主なカラム |
|---------|------|-----------|
| exports_imports_by_commodity_and_country_monthly | 輸出入・年・月・統計品目番号（9桁）・国ごとの数量と金額（1988年〜） | flow / year / month / hs_code / hs2 / hs4 / hs6 / country_code / country_name / unit1 / unit2 / quantity1 / quantity2 / value_thousand_yen / release |
| source_files | 取得したファイルの一覧。1 行が 1 つのファイル | source_url / page_url / sha256 / bytes / retrieved_at |

財務省の普通貿易統計のうち、品別国別表（全国分）です。輸出と輸入それぞれについて、統計品目番号
（9桁）と国の組ごとに、月の数量と金額を持ちます。1988年から最新の公表月まで、約5,000万行あります。
数量も金額も0の月は行にしていません。

## 統計品目番号

`hs_code` は輸出入統計品目表の統計品目番号（9桁）で、先頭6桁が国際的な HS コードです。
`hs2`（類）・`hs4`（項）・`hs6`（号）で上位の分類に集計できます。輸出と輸入で品目表が別なので、
同じ番号でも中身が違うことがあります。品目は年によって新設・統合されます。
「03XXXXXXA」のように X を含む番号は、原典が個別の品目を出さずにまとめた行です。

品目名はこのテーブルにありません。税関の輸出統計品目表・輸入統計品目表で引いてください。

## 数量と金額

金額 `value_thousand_yen` の単位は千円です。輸出は FOB、輸入は CIF の価格です。
数量は第1数量・第2数量の2つがあり、単位は `unit1`・`unit2` に入っています（KG・NO=個数 など）。
品目ごとに単位が違うので、品目をまたいで数量を足さないでください。

```sql
-- 2024年 国別の輸出額の上位（兆円）
SELECT country_name, round(sum(value_thousand_yen) / 1e9, 1) AS export_trillion_yen
FROM e_stat.trade.exports_imports_by_commodity_and_country_monthly
WHERE flow = 'export' AND year = 2024
GROUP BY country_name
ORDER BY export_trillion_yen DESC
LIMIT 5;
```

品目で絞る問い合わせは、`hs_code` の範囲（`hs_code LIKE '8703%'` など）で絞ると読む量が少なくなります。
行は統計品目番号の順に並べて書いてあり、1つの行グループに近い番号の行がまとまっています。

## 新しい年の値

2024年までは確定値を一度取り込んだもので、2025年からは毎日の更新で e-Stat から取り直して置き換えます。新しい年の値は確報・速報で、後から直ることがあります。`release` に、その行を取った
ファイルの公表の段階（確定・確々報・確報・輸入9桁速報 など）が入っています。

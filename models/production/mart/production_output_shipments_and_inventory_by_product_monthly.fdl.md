---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: production.output_shipments_and_inventory_by_product_monthly
title:
  ja: 品目別の生産・出荷・在庫（月次）
  en: Production, shipments, and inventory by product (monthly)
description:
  ja: |-
    経済産業省生産動態統計の月報の統計表（確報）を、月・調査票・品目・アイテム（生産・出荷・在庫など）ごとに縦に持つテーブルです。2022年1月から最新の公表月まで、約110の調査票・2,200品目を収録しています。

    - 単位はアイテムごとに違います（t・台・千円 など）
    - 合計・中間計の品目と内訳の品目が同じ列に並びます
    - 秘匿の値（X）は NULL です
    - 品目番号・品目名・単位は年の切れ目で変わることがあります。確定した年の値は年間補正の前の値です
  en: |-
    The statistical tables of the monthly report (final figures) of the Current Survey of Production of the Ministry of Economy, Trade and Industry, in long format by month, survey form, product, and item (production, shipments, inventory, and others). It covers January 2022 through the latest published month, with about 110 survey forms and 2,200 products.

    - Units differ by item (t, units, thousand yen, and others).
    - Total and subtotal products are in the same column as their breakdown products.
    - Suppressed values (X) are NULL.
    - Product numbers, product names, and units can change at the turn of a year. The values of a finalized year are the values before the annual correction.
topics:
  - e-stat
  - 生産動態統計
  - 経済産業省
  - 鉱工業
  - 生産
  - 出荷
  - 在庫
  - 月次
primary_key: [time, form_code, product_code, item_symbol, unit]
sources:
  - id: files-00550200
    url: https://www.e-stat.go.jp/stat-search/files?toukei=00550200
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
  - name: form_code
    title:
      ja: 調査票番号
      en: Questionnaire number
    description:
      ja: 調査票の番号（4桁。1010 = 鉄鋼月報（その１） など）
      en: Number of the questionnaire (4 digits. 1010 = monthly report on iron and steel (part 1), etc.)
  - name: form_name
    title:
      ja: 調査票名
      en: Questionnaire name
    description:
      ja: 調査票の名前（鉄鋼月報（その１）銑鉄・フェロアロイ・粗鋼… など）
      en: Name of the questionnaire ("鉄鋼月報（その１）銑鉄・フェロアロイ・粗鋼…" (monthly report on iron and steel (part 1), pig iron, ferroalloys, crude steel…), etc.)
  - name: category
    title:
      ja: 項目
      en: Item
    description:
      ja: 品目の項目（製品・原材料・労務・生産能力 など）
      en: Entry of the product item (product, raw material, labor, production capacity, etc.)
  - name: product_code
    title:
      ja: 品目番号
      en: Item number
    description:
      ja: 調査票の中の品目の番号（4桁）。調査票をまたいで同じ番号が出るので、form_code と組で使う。調査票の改正で年の切れ目に別の品目へ振り直されることがある（3010/0106 は2022年がポリエステル短繊維、2026年がポリエチレン長繊維）ので、年をまたいで系列にするときは品目名も確かめる
      en: Number of the commodity item in the questionnaire (4 digits). The same number appears across questionnaires, so use it in combination with form_code. Revisions of questionnaires may reassign it to a different item at a year boundary (3010/0106 is polyester staple fiber in 2022 and polyethylene filament in 2026), so also check the item name when building series across years
  - name: product_name
    title:
      ja: 品目名
      en: Item name
    description:
      ja: 品目の名前。合計・中間計の品目も同じ列に並ぶ（原典の「参考資料(中間計項目一覧)」）
      en: 'Product item name. Total and subtotal items are in the same column (see "参考資料(中間計項目一覧)" (reference material: list of subtotal items) in the source)'
  - name: item_symbol
    title:
      ja: アイテム記号
      en: Item symbol
    description:
      ja: 品目の中のアイテムの記号（A・B…）
      en: Item letter within the product item (A, B...)
  - name: item_name
    title:
      ja: アイテム名
      en: Item name
    description:
      ja: 生産数量・販売金額・月末在庫などの名前。調査票ごとに名前と並びが違う
      en: Names such as production quantity, sales value and end-of-month inventory. Names and order differ by survey form
  - name: unit
    title:
      ja: 単位
      en: Unit
    description:
      ja: 単位（t・kl・台・千円・人 など）。アイテムごとに違うので、アイテムをまたいで足さない。同じ品目でも年によって単位が変わることがある（6121/0119 は2023年まで t、2024年から kg）
      en: Unit (t, kl, units, thousand yen, persons, etc.). It differs by item, so do not add across items. The unit may change by year even for the same item (6121/0119 is in t up to 2023 and kg from 2024)
  - name: value
    title:
      ja: 値
      en: Value
    description:
      ja: 値。原典の「X」（秘匿）は NULL。品種振替・投入（石油製品）は負の値がある
      en: Value. "X" (suppressed) in the source is NULL. Product transfers and inputs (petroleum products) have negative values
  - name: source_sha256
    title:
      ja: 元のファイル
      en: Source file
    description:
      ja: この行を作った Excel ファイルの sha256。source_files の sha256 と結合すると、取得した URL と日時を確認できる
      en: sha256 of the Excel file that produced this row. Joining with sha256 in source_files gives the URL and date and time of retrieval
  - name: source_sheet
    title:
      ja: 元のシート
      en: Source sheet
    description:
      ja: この行を読んだシートの名前（実数表）
      en: Name of the sheet from which this row was read (actual numbers table)
  - name: source_row
    title:
      ja: 元の行番号
      en: Source row number
    description:
      ja: この行を読んだシートの行番号（1 から）
      en: Row number of the sheet from which this row was read (starting from 1)
---
# 経済産業省生産動態統計 品目別の生産・出荷・在庫（月次）

| テーブル | 内容 | 主なカラム |
|---------|------|-----------|
| output_shipments_and_inventory_by_product_monthly | 月報の統計表（確報）。月 × 調査票 × 品目 × アイテム（生産数量・販売金額・月末在庫など）の値。2022年1月〜 | time / form_code / form_name / product_code / product_name / item_name / unit / value |
| source_files | 取得したファイルの一覧。1 行が 1 つのファイル | source_url / page_url / sha256 / bytes / retrieved_at |

経済産業省生産動態統計の月報のうち、統計表（確報）の実数表です。鉄鋼・非鉄金属・機械・化学・
窯業・紙・繊維・石油製品などの約110の調査票、2,200品目について、生産・出荷（販売）・在庫・受入・
消費・従事者数などを月ごとに持ちます。2022年1月分から統計表の形がそろったので、そこから収録して
います。毎日の更新で、2022年からの年ごとの最新のファイルを取り直して置き換えます。

## 品目とアイテム

1行が「調査票 × 品目 × アイテム × 月」の値です。品目番号は調査票の中の番号なので、`form_code` と
組で使います。アイテム（`item_name`）の名前と並びは調査票ごとに違い、単位もアイテムごとに違います
（t・kl・台・個・千円・人 など）。アイテムや単位をまたいで足さないでください。

合計・中間計の品目と内訳の品目が同じ列に並びます。品種振替・投入（石油製品）は負の値になることが
あります。秘匿の値（X）と不詳の値（***）は NULL です。

## 年の切れ目

調査票の改正で、品目番号・品目名・単位が年の切れ目（12月から1月）で変わることがあります。
同じ `form_code` と `product_code` が、翌年には別の品目を指すことがあります（3010/0106 は2022年が
ポリエステル短繊維、2026年がポリエチレン長繊維）。年をまたいで系列にするときは、品目名と単位も
確かめてください。原典は切れ目をつなぐためのリンク係数を別のシートで出していますが、このテーブルには
入れていません。

各年の値は、その年の12月分の月報（確報）の値です。原典は翌年の1月分で前年分の年間補正をしますが、
このテーブルの確定した年の値は年間補正の前の値です。

```sql
-- 2026年8月の自動車の生産数量
SELECT product_name, unit, value
FROM e_stat.production.output_shipments_and_inventory_by_product_monthly
WHERE time = '2026000808' AND form_code = '2400' AND item_name = '生産数量'
ORDER BY product_code;
```

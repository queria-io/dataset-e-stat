---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: social_demographic_statistics.economic_base_by_prefecture_annual
title:
  ja: C 経済基盤（都道府県）
  en: C Economic base (prefectures)
description:
  ja: '社会・人口統計体系の C 経済基盤（都道府県）のテーブルです。県民所得、事業所数、農業・製造業・商業の生産額などの指標を収録しています。主な出典は県民経済計算、経済センサス、農林業センサスです。


    - 統計表: https://www.e-stat.go.jp/stat-search/database?statdisp_id=0000010103

    - 項目定義: https://www.e-stat.go.jp/koumoku/koumoku_teigi/C'
  en: 'The "Economic base (prefectures)" group of the System of Social and Demographic
    Statistics. It has indicators such as prefectural income, number of establishments,
    and output of agriculture, manufacturing, and commerce. The main sources are the
    National Accounts of Prefectures, the Economic Census, and the Census of Agriculture
    and Forestry.


    - Statistical table: https://www.e-stat.go.jp/stat-search/database?statdisp_id=0000010103

    - Item definitions: https://www.e-stat.go.jp/koumoku/koumoku_teigi/C'
topics:
- e-stat
- 社会・人口統計体系
- 都道府県
primary_key:
- item_code
- area_code
- year
sources:
- statistics-00200502
columns:
- name: item_code
  title:
    ja: 分類事項コード
    en: Classification item code
  description:
    ja: 統計指標の項目符号。分野1文字（A〜K）+ 大分類1桁 + 小分類1桁 + 項目2桁 の5桁で、その下に副区分が付いたものが7桁以上（A1101 総人口
      / A110101 総人口（男））。副区分は1階層だけで、5桁を超えるコードの親は先頭5桁。項目と副区分が同じ列に混在するため、item_code を絞らずに
      value を合計すると二重計上になる。符号の定義は https://www.stat.go.jp/data/ssds/2.html
    en: Item code of the statistical indicator. 5 characters consisting of 1 field
      letter (A-K) + 1-digit major category + 1-digit minor category + 2-digit item;
      codes with a subcategory below are 7 characters or more (A1101 total population
      / A110101 total population (male)). There is only one level of subcategory,
      and the parent of a code longer than 5 characters is its first 5 characters.
      Items and subcategories are mixed in the same column, so summing value without
      narrowing by item_code results in double counting. For code definitions see
      https://www.stat.go.jp/data/ssds/2.html
  dimension: categorical
- name: item_name
  title:
    ja: 分類事項名
    en: Classification item name
  description:
    ja: item_code に対応する指標名。「J110203_現に保護を受けた生活保護被保護実世帯数（高齢者世帯）」のようにコードが前置される。統計表によって表記ゆれがあるため、絞り込みは
      item_name ではなく item_code で行う
    en: Indicator name corresponding to item_code. The code is prefixed, as in "J110203_現に保護を受けた生活保護被保護実世帯数（高齢者世帯）"
      (actual number of households receiving public assistance, elderly households).
      Spelling varies between statistical tables, so filter by item_code, not item_name
  dimension: categorical
- name: item_parent_code
  description:
    ja: 上位項目の符号。5桁の項目は NULL。item_parent_code IS NULL で項目だけ、item_parent_code = 'J1104'
      でその副区分だけを取れる。副区分が親を分割している保証は無く、A1101 のように男女で分割される系統もあれば、J1102 のように「うち」項目だけが並んで親に届かない系統もある。親自身がデータを持たないこともある（分類項目名だけが定義され、副区分のみ公開されている系統が621件）
    en: 'Code of the parent item. NULL for 5-digit items. item_parent_code IS NULL
      gives items only, and item_parent_code = ''J1104'' gives only its subdivisions.
      There is no guarantee that subdivisions partition the parent: some series such
      as A1101 are split by sex, while others such as J1102 list only "うち" (of which)
      items that do not add up to the parent. The parent itself may have no data (there
      are 621 series where only the classification item name is defined and only subdivisions
      are published)'
- name: area_code
  title:
    ja: 地域コード
    en: Area code
  description:
    ja: 都道府県の標準地域コード（5桁、末尾3桁は 000）。全国計 00000 の行を含むため、area_code を絞らずに合計すると二重計上になる。soumu.code.municipalities
      の area_code と同体系
    en: Standard area code of the prefecture (5 digits, last 3 digits 000). Includes
      the row for the national total 00000, so summing without filtering by area_code
      results in double counting. Same code system as area_code in soumu.code.municipalities
  entity: jp.prefecture
- name: area_name
  title:
    ja: 地域名
    en: Area name
  description:
    ja: 地域名。都道府県名、または全国計の「全国」
    en: Area name. Prefecture name, or "全国" (nationwide) for the national total
- name: time_name
  title:
    ja: 時間軸名
    en: Time axis name
  description:
    ja: 時間軸の名称。「2020年度」のような西暦の年度／年表記で、和暦は含まない。最も古い行は1975年度だが、収録の開始年も終了年も表・指標によって違う
    en: Name of the time axis. Western-calendar fiscal year or year notation such
      as "2020年度" (FY2020); Japanese era years are not included. The oldest row is
      FY1975, but the start and end years of coverage differ by table and indicator
- name: year
  title:
    ja: 年
    en: Year
  description:
    ja: time_name から抽出した西暦4桁。年度表記の場合は年度の開始年（2020年度 → 2020）
    en: 4-digit Western year extracted from time_name. For fiscal year notation, the
      starting year of the fiscal year ("2020年度" (FY2020) → 2020)
- name: unit
  title:
    ja: 単位
    en: Unit
  description:
    ja: 統計値の単位（人、世帯、千円、％ など）。指標ごとに違うため、item_code を絞らずに value を合計・比較しても意味を持たない。単位を持たない指標は「－」または空
    en: Unit of the statistical value (persons, households, thousand yen, %, etc.).
      It differs by indicator, so summing or comparing value without narrowing by
      item_code is meaningless. Indicators without a unit have "－" or are empty
- name: value
  title:
    ja: 統計値
    en: Statistical value
  description:
    ja: 統計値。単位は unit 列を参照。元データが「-」「X」などの非数値だった場合は NULL
    en: Statistical value. See the unit column for the unit. NULL if the source data
      was non-numeric, such as "-" or "X"
---
# C 経済基盤

県内総生産、事業所数、課税対象所得など、地域の経済活動に関する指標を収録します。

- 都道府県: `e_stat.social_demographic_statistics.economic_base_by_prefecture_annual`
- 市区町村: `e_stat.social_demographic_statistics.economic_base_by_city_annual`（廃置分合処理済）

項目定義: [社会・人口統計体系 C](https://www.e-stat.go.jp/koumoku/koumoku_teigi/C)

## 代表的な指標

| item_code | 指標 |
|-------|------|
| C120110 | 課税対象所得 |
| C1127 | 県内総生産額（第３次産業）（平成27年基準） |
| C210847 | 事業所数（民営）（宿泊業、飲食サービス業） |

産業別・基準年別に多数の指標があるため、`items`（`table_title = 'Ｃ　経済基盤'`）での検索が有効です。

## 都道府県別の課税対象所得ランキング（最新年）

```sql
SELECT area_name, MAX(value) AS taxable_income
FROM e_stat.social_demographic_statistics.economic_base_by_prefecture_annual
WHERE item_code = 'C120110'
  AND area_name <> '全国'
  AND year = (SELECT MAX(year) FROM e_stat.social_demographic_statistics.economic_base_by_prefecture_annual WHERE item_code = 'C120110')
GROUP BY area_name
ORDER BY taxable_income DESC
LIMIT 10
```

## 全国の課税対象所得の推移

```sql
SELECT year, MAX(value) AS taxable_income
FROM e_stat.social_demographic_statistics.economic_base_by_prefecture_annual
WHERE item_code = 'C120110' AND area_name = '全国'
GROUP BY year
ORDER BY year
```

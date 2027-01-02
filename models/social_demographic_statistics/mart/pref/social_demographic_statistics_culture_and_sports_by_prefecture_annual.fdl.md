---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: social_demographic_statistics.culture_and_sports_by_prefecture_annual
title:
  ja: G 文化・スポーツ（都道府県）
  en: G Culture and sports (prefectures)
description:
  ja: '社会・人口統計体系の G 文化・スポーツ（都道府県）のテーブルです。投票率、宿泊者数（国内・外国人）、客室稼働率などの指標を収録しています。主な出典は衆議院議員選挙、宿泊旅行統計調査です。


    - 統計表: https://www.e-stat.go.jp/stat-search/database?statdisp_id=0000010107

    - 項目定義: https://www.e-stat.go.jp/koumoku/koumoku_teigi/G'
  en: 'The "Culture and sports (prefectures)" group of the System of Social and Demographic
    Statistics. It has indicators such as voter turnout, number of guests (domestic
    and foreign), and room occupancy rate. The main sources are the general elections
    of the House of Representatives and the Overnight Travel Statistics Survey.


    - Statistical table: https://www.e-stat.go.jp/stat-search/database?statdisp_id=0000010107

    - Item definitions: https://www.e-stat.go.jp/koumoku/koumoku_teigi/G'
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
# G 文化・スポーツ

公民館・図書館などの社会教育施設、社会教育・社会体育の職員数など、文化・スポーツに関する指標を収録します。

- 都道府県: `e_stat.social_demographic_statistics.culture_and_sports_by_prefecture_annual`
- 市区町村: `e_stat.social_demographic_statistics.culture_and_sports_by_city_annual`（廃置分合処理済）

項目定義: [社会・人口統計体系 G](https://www.e-stat.go.jp/koumoku/koumoku_teigi/G)

## 代表的な指標

| item_code | 指標 |
|-------|------|
| G1201 | 公民館数 |
| G1101 | 社会教育関係職員数 |
| G1103 | 社会教育主事数 |

## 都道府県別の公民館数ランキング（最新年）

```sql
SELECT area_name, MAX(value) AS community_centers
FROM e_stat.social_demographic_statistics.culture_and_sports_by_prefecture_annual
WHERE item_code = 'G1201'
  AND area_name <> '全国'
  AND year = (SELECT MAX(year) FROM e_stat.social_demographic_statistics.culture_and_sports_by_prefecture_annual WHERE item_code = 'G1201')
GROUP BY area_name
ORDER BY community_centers DESC
LIMIT 10
```

## 全国の公民館数の推移

```sql
SELECT year, MAX(value) AS community_centers
FROM e_stat.social_demographic_statistics.culture_and_sports_by_prefecture_annual
WHERE item_code = 'G1201' AND area_name = '全国'
GROUP BY year
ORDER BY year
```

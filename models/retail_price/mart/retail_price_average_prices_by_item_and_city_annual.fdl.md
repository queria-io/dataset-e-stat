---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: retail_price.average_prices_by_item_and_city_annual
title:
  ja: 調査品目の年平均価格（市別）
  en: Annual average prices of surveyed items (by city)
description:
  ja: '小売物価統計調査の調査品目の年平均価格（円）を、都道府県庁所在市と人口15万以上の市ごとに2000年から持つテーブルです。


    - 数量規格が品目ごとに違うので、品目をまたいで価格を比べられません

    - その年その市で調査していない組合せは NULL です'
  en: 'The annual average prices (in yen) of the items surveyed in the Retail Price
    Survey, for prefectural capital cities and cities with a population of 150,000
    or more, since 2000.


    - Quantity specifications differ by item, so you cannot compare prices across
    items.

    - Combinations that were not surveyed in that city in that year are NULL.'
topics:
- e-stat
- 小売物価統計調査
- 小売価格
- 価格
- 物価
- 品目
- 市区町村
primary_key:
- cat02
- area_code
- time
sources:
- id: database-0003420453
  url: https://www.e-stat.go.jp/stat-search/database?statdisp_id=0003420453
columns:
- name: cat02
  title:
    ja: 品目コード
    en: Item code
  description:
    ja: 品目コード（5桁）。e-Stat の分類軸「銘柄」で、階層は無く全品目が同じ高さに並ぶ。品目番号は item_name の先頭にも付く。2015年1月・2020年1月の符号変更で同じ品目に新旧2つのコードがあることがあり、item_note
      に移動先の番号が入る
    en: Item code (5 digits). The e-Stat classification axis "銘柄" (brand/specification);
      there is no hierarchy and all items are at the same level. The item number is
      also prefixed to item_name. Due to code changes in January 2015 and January
      2020, the same item may have both an old and a new code, and item_note contains
      the destination number
  dimension: categorical
- name: item_name
  title:
    ja: 品目名
    en: Item name
  description:
    ja: cat02 に対応する品目名。「1001 うるち米(単一原料米,「コシヒカリ」)」のように品目番号が前置され、末尾に【…】の注記が付くことがある
    en: Item name corresponding to cat02. The item number is prefixed, as in "1001
      うるち米(単一原料米,「コシヒカリ")」 (nonglutinous rice, single variety, Koshihikari), and a
      【…】 note may be appended at the end
  dimension: categorical
- name: item_note
  title:
    ja: 品目の注記
    en: Note on item
  description:
    ja: item_name の末尾に付く【…】の注記。調査終了年（【2021年12月調査終了】）、符号変更（【2015年01月から3511 電気代】）、表章単位（【表章単位：割合】）などで、注記の無い品目は
      NULL。現役の品目だけを見るなら調査終了の注記を除く
    en: '【…】 note at the end of item_name. Survey end year (【2021年12月調査終了】 (survey
      ended December 2021)), code change (【2015年01月から3511 電気代】 (3511 electricity charges
      from January 2015)), presentation unit (【表章単位：割合】 (presentation unit: ratio)),
      etc. NULL for items without a note. To see only current items, exclude those
      with a survey-ended note'
- name: area_code
  title:
    ja: 地域コード
    en: Area code
  description:
    ja: '地域コード（5桁）。統計に用いる標準地域コードそのものなので soumu.code.municipalities と直接つながる（実測: 95コード中88。残る7つは政令指定都市へ移行する前の市のコードで、現行の一覧には無い）。cpi.price_indexes_by_item（01A01
      形式）や household.expenditure_by_item（01003 形式）とは体系が違い、そちらは area_name の先頭5桁がこのコードにあたる。東京は
      13100 特別区部で、特別区をまとめた1行'
    en: 'Area code (5 digits). It is the standard area code used in statistics itself,
      so it links directly to soumu.code.municipalities (measured: 88 of 95 codes.
      The remaining 7 are codes of cities before they became designated cities and
      are not in the current list). The scheme differs from cpi.price_indexes_by_item
      (01A01 format) and household.expenditure_by_item (01003 format); for those,
      the first 5 digits of area_name correspond to this code. Tokyo is 13100 special
      ward area, a single row combining the special wards'
  entity: jp.city
- name: area_name
  title:
    ja: 市名
    en: City name
  description:
    ja: area_code に対応する市の名称。cpi や household と違いコードは前置されない。末尾に【…】の注記が付くことがある
    en: Name of the city corresponding to area_code. Unlike cpi and household, no
      code is prefixed. A note in 【…】 may be appended at the end
- name: area_note
  title:
    ja: 市の注記
    en: City note
  description:
    ja: area_name の末尾に付く【…】の注記で、その市のコードが有効な期間。注記の無い市は NULL。政令指定都市への移行や合併で同じ市に複数のコードがある（浦和市
      11204 →さいたま市 11244 →さいたま市 11100、新潟市 15201 → 15100 など）ので、市の時系列を通して見るときはコードではなく市の名称で寄せるか、code.municipality_changes
      で対応させる
    en: Period during which the city's code was valid, given in the 【…】 note at the
      end of area_name. NULL for cities without a note. The same city has more than
      one code because of transition to a designated city or mergers (Urawa City 11204
      → Saitama City 11244 → Saitama City 11100, Niigata City 15201 → 15100, etc.),
      so to follow a city's time series, match by city name instead of code, or map
      with code.municipality_changes
- name: time
  title:
    ja: 時間軸コード
    en: Time axis code
  description:
    ja: 時間軸コード。年次だけで 2024000000 の形
    en: Time axis code. Annual only, in the form 2024000000
- name: time_name
  title:
    ja: 時間軸名
    en: Time axis name
  description:
    ja: 時間軸の名称。「2024年」
    en: Name of the time axis. "2024年" (year 2024)
- name: year
  title:
    ja: 年
    en: Year
  description:
    ja: time から切り出した西暦4桁。2000〜2025で欠けは無い
    en: 4-digit Western year extracted from time. No gaps from 2000 to 2025
- name: unit
  title:
    ja: 単位
    en: Unit
  description:
    ja: 単位。全行「円」が入るが、火災・地震保険料の5品目だけは実際には保険料率（割合）で、この列では見分けられない。item_note の【表章単位：割合】で判別する。3186・3187
      は2024年までが円、2025年から割合
    en: 'Unit. All rows contain "円" (yen), but only the 5 items of fire and earthquake
      insurance premiums are actually premium rates (ratios) and cannot be distinguished
      by this column. Identify them by 【表章単位：割合】 (tabulation unit: ratio) in item_note.
      3186 and 3187 are in yen up to 2024 and ratios from 2025'
- name: value
  title:
    ja: 年平均価格
    en: Annual average price
  description:
    ja: 年平均価格。その年その市で調査していない品目は NULL（全体の22%）。公立高校授業料や保育料のように無償化で 0 の行、電気代の燃料費調整単価のように負の行もある
    en: Annual average price. Items not surveyed in that city that year are NULL (22%
      of the total). Some rows are 0 due to free-of-charge policies, such as public
      high school tuition and childcare fees, and some are negative, such as the fuel
      cost adjustment unit price for electricity
---
# 小売物価統計調査 調査品目の年平均価格（average_prices_by_item_and_city_annual）

同じ品物が市によっていくらで売られているかを、指数ではなく円のまま収録します。テーブルは `e_stat.retail_price.average_prices_by_item_and_city_annual`。2000年から2025年までの1,207,312行です。

出典: [総務省統計局 小売物価統計調査（動向編） 調査品目の年平均価格](https://www.e-stat.go.jp/stat-search/database?statdisp_id=0003420453)

## 列の使い方

地域は都道府県庁所在市及び人口15万以上の市で、1年に載るのは71〜81市です。47都道府県すべてに1市以上ありますが、全国計の行はありません。

## 品目を探す

```sql
SELECT DISTINCT cat02, item_name
FROM e_stat.retail_price.average_prices_by_item_and_city_annual
WHERE item_name LIKE '%コーヒー%'
ORDER BY cat02
```

## 同じ品目の市別価格

食パン（`01021`）の2024年の価格を高い順に並べます。2024年は那覇市の718円が最も高く、函館市の304円が最も安い値です。

```sql
SELECT area_name, value
FROM e_stat.retail_price.average_prices_by_item_and_city_annual
WHERE cat02 = '01021' AND year = 2024 AND value IS NOT NULL
ORDER BY value DESC
```

## ある市の価格の推移

```sql
SELECT year, value
FROM e_stat.retail_price.average_prices_by_item_and_city_annual
WHERE cat02 = '01021' AND area_code = '13100'
ORDER BY year
```

## 都道府県を付けて見る

`area_code` は5桁の標準地域コードそのものなので、`soumu.code.municipalities` と直接つなげます。

```sql
SELECT m.prefecture, p.area_name, p.value
FROM e_stat.retail_price.average_prices_by_item_and_city_annual p
JOIN soumu.code.municipalities m ON m.area_code = p.area_code
WHERE p.cat02 = '01021' AND p.year = 2024 AND p.value IS NOT NULL
ORDER BY p.value DESC
```

## 品目をまたいで価格を比べない

価格は品目ごとに決められた数量（1kg当たり・100g当たりなど）に対する額ですが、その数量はこの表に入っていません。`value` を品目間で並べても意味を持ちません。比べられるのは同じ品目の市どうしか、同じ品目・同じ市の年どうしです。数量の規格は[統計局の調査品目及び基本銘柄](https://www.stat.go.jp/data/kouri/doukou/3.html#meigara)にあります。

## 単位が円でない品目がある

`unit` は全行「円」ですが、火災・地震保険料の5品目（`03182`〜`03184`, `03186`, `03187`）は保険料率で、実際の単位は割合です。見分けられるのは `item_note` の【表章単位：割合】だけです。`value` が 0 の行（公立高校授業料や保育料の無償化）と、負の行（電気代の燃料費調整単価）もあります。

## その年に調査していない組合せは NULL

市と品目の組合せの22%は `value` が NULL です。調査を終えた品目も掲載を終えた市も行としては残るので、その年に実際に値がある組合せだけが必要なら `value IS NOT NULL` で絞ります。

## 市のコードは政令指定都市への移行で変わる

`soumu.code.municipalities` とつながるのは95コード中88件です。つながらない7件は政令指定都市になる前のコードで、`area_note` に有効期間が入ります。

```
浦和市 11204（〜2001年4月） → さいたま市 11244（2001年5月〜2003年3月） → さいたま市 11100
新潟市 15201（〜2007年3月） → 新潟市 15100
```

市の時系列を通して見るときは、コードではなく市の名称で寄せるか `code.municipality_changes` で対応させます。

## cpi.price_indexes_by_item との違い

`cpi.price_indexes_by_item` は地域ごとに2020年 = 100 に揃えた指数なので、市どうしの水準は比べられません。比べられるのは同じ地域の時間変化です。円の水準で市を並べられるのはこの表です。地域コードの体系も違い、`cpi.price_indexes_by_item` は `01A01` 形式、`household.expenditure_by_item` は `01003` 形式で、どちらも `area_name` の先頭5桁がこの表の `area_code` にあたります。

全国統一価格品目（たばこ・郵便料金など）は市別に調査しないのでこの表にはありません。

## 補足: 小売物価統計調査 調査品目の年平均価格（retail_price スキーマ）

| テーブル | 内容 | 主なカラム |
|---------|------|-----------|
| average_prices_by_item_and_city_annual | 都道府県庁所在市及び人口15万以上の市の品目別年平均価格 | cat02 / item_name / item_note / area_code / area_name / year / unit / value |

地域は延べ95コードで、1年に載るのは71〜81市です。47都道府県すべてに1市以上ありますが、
全国計の行はありません。品目は延べ872銘柄で、1年に載るのは534〜693です。市と品目の
組合せの22%は `value` が NULL で、その年その市で調査していないことを表します。

#### 単位が円でない品目がある

`unit` は全行「円」ですが、火災・地震保険料の5品目（3182〜3184, 3186, 3187）は保険料率で、
実際の単位は割合です。見分けられるのは `item_note` の【表章単位：割合】だけです。3186・3187
は2024年までが円、2025年から割合なので、同じ品目コードで単位が切り替わります。

#### 調査を終えた品目と市が同じ列に残る

品目名と市名の末尾には【2021年12月調査終了】【2015年01月から3511 電気代】のような注記が
付きます。`item_note` / `area_note` がその注記で、注記の無い行は NULL です。現役の品目だけを
見るときは調査終了の注記を除きます。

## 補足: retail_price.average_prices_by_item_and_city_annual

品目ごとの小売価格を「円」そのもので市別に収録する。
cpi.price_indexes_by_item が地域ごとに2020年=100 に揃えた指数で水準を比べられないのに対して、こちらは同じ年の市どうしを金額のまま比べられる。
収録は2000年〜2025年の26年、1,207,312行。
品目ごとの数量規格（1kg当たり・100g当たりなど）はこの表に入っていないので、品目をまたいで価格を比べることはできない。
全国統一価格品目（たばこ・郵便料金など）は市別の調査をしないのでこの表に無く、別の統計表に載る。

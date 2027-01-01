---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: crop.vegetable_production_by_prefecture_annual
title:
  ja: 都道府県別の野菜の作付面積・収穫量・出荷量（野菜生産出荷統計）
  en: Vegetable planted area, harvest, and shipment by prefecture (Vegetable Production
    and Shipment Statistics)
description:
  ja: '作物統計調査の野菜の作付面積・収穫量・出荷量を、都道府県別・品目別・作型別に2003年産から持つテーブルです。


    - 年間の量は season = ''計''、品目の量は subset IS NULL の行だけを見てください

    - 主産県だけを調べる年産があり、調べていない県は NULL です。全国の値は全国の行で見てください'
  en: 'The planted area, harvest, and shipment of vegetables from the Crop Statistics
    Survey, by prefecture, item, and cropping season, since the 2003 crop year.


    - For annual quantities, look only at rows with season = ''計'' (total), and for
    item quantities, only at rows with subset IS NULL.

    - In some crop years, only major producing prefectures are surveyed, and prefectures
    that were not surveyed are NULL. Use the national rows for national values.'
topics:
- e-stat
- 作物統計調査
- 野菜生産出荷統計
- 野菜
- 農業
- 収穫量
- 出荷量
- 作付面積
- キャベツ
- 都道府県
sources:
- statistics-00500215
- id: sakkyou_yasai
  url: https://www.maff.go.jp/j/tokei/kouhyou/sakumotu/sakkyou_yasai/
columns:
- name: year
  title:
    ja: 年産
    en: Crop year
  description:
    ja: 年産（西暦4桁）。2003〜2024。その年に収穫されたもの（作型によって前年の秋に植えたものを含む）
    en: Crop year (4-digit Western year). 2003~2024. Produce harvested in that year
      (including crops planted the previous autumn, depending on the cropping type)
- name: crop
  title:
    ja: 品目
    en: Item
  description:
    ja: 品目名（キャベツ、だいこん、トマト、ばれいしょ など41品目）。原典の表記のまま。ばれいしょは年によって「ばれいしょ（じゃがいも）」と書かれるのを「ばれいしょ」にそろえている
    en: Item name (41 items such as "キャベツ" (cabbage), "だいこん" (daikon radish), "トマト"
      (tomato), and "ばれいしょ" (potato)). As written in the source data. "ばれいしょ（じゃがいも）"
      (potato), used in some years, is unified to "ばれいしょ"
- name: season
  title:
    ja: 作型
    en: Cropping type
  description:
    ja: 作型。計=年間の合計、ほかは春・夏・秋・冬・春夏・夏秋・秋冬・冬春・春植え・秋植え・その他・温室。品目によって分け方が違い、作型の無い品目は計だけ。作型を足すと計になるので、計と一緒に合計しない
    en: Cropping type. "計"=annual total; the others are spring, summer, autumn, winter,
      spring-summer, summer-autumn, autumn-winter, winter-spring, spring planting,
      autumn planting, other, and greenhouse. The classification differs by item,
      and items without cropping types have only "計". The cropping types add up to
      "計", so do not sum them together with "計"
- name: subset
  title:
    ja: うち内訳
    en: Of which, breakdown
  description:
    ja: 「うち」の内訳（ミニトマト、加工用トマト、ししとう、サラダ菜、ながいも）。同じ品目・作型の subset IS NULL の行の内数。品目全体の行は
      NULL
    en: Breakdown marked "うち" (of which) (cherry tomatoes, processing tomatoes, shishito
      peppers, salad greens, Chinese yams). Included in the subset IS NULL row of
      the same item and cropping type. NULL for rows of the whole item
- name: area_code
  title:
    ja: 地域コード
    en: Area code
  description:
    ja: 標準地域コード（5桁）。00000=全国、XX000=都道府県
    en: Standard area code (5 digits). 00000=nationwide, XX000=prefecture
  entity: jp.prefecture
- name: area_name
  title:
    ja: 地域名
    en: Area name
  description:
    ja: 地域名（全国、北海道、茨城県、群馬県 など）
    en: Area name ("全国" (nationwide), "北海道" (Hokkaido), "茨城県" (Ibaraki Prefecture),
      "群馬県" (Gunma Prefecture), etc.)
- name: prefecture_code
  title:
    ja: 都道府県コード
    en: Prefecture code
  description:
    ja: 都道府県コード（2桁）。全国は NULL
    en: Prefecture code (2 digits). NULL for nationwide
  entity: jp.prefecture
- name: planted_area_ha
  title:
    ja: 作付面積
    en: Planted area
  description:
    ja: 作付面積（ha）。調べていない県・事実のないものは NULL
    en: Planted area (ha). NULL for prefectures not surveyed and where there is no
      occurrence
- name: yield_kg_per_10a
  title:
    ja: 10a当たり収量
    en: Yield per 10 a
  description:
    ja: 10a当たり収量（kg）
    en: Yield per 10a (kg)
- name: harvest_t
  title:
    ja: 収穫量
    en: Harvest quantity
  description:
    ja: 収穫量（t）。調べていない県・事実のないものは NULL
    en: Harvest quantity (t). NULL for prefectures not surveyed and where there is
      no occurrence
- name: shipment_t
  title:
    ja: 出荷量
    en: Shipment volume
  description:
    ja: 出荷量（t）。収穫量のうち市場などに出したもので、自家消費などを除く
    en: Shipment quantity (t). The part of the harvest sent to markets etc., excluding
      home consumption and the like
---
# 野菜生産出荷統計（vegetable_production_by_prefecture_annual）

キャベツ・だいこん・トマトなど41品目の野菜について、作付面積・10a当たり収量・収穫量・出荷量を都道府県別・年産別に収録します。

- `e_stat.crop.vegetable_production_by_prefecture_annual`: 87,492行

収録は2003〜2024年産です。地域は全国と47都道府県です。

出典: [農林水産省 作物統計調査 作況調査（野菜）](https://www.e-stat.go.jp/statistics/00500215)

## 群馬県と茨城県のキャベツの収穫量

```sql
SELECT year, area_name, harvest_t
FROM e_stat.crop.vegetable_production_by_prefecture_annual
WHERE crop = 'キャベツ' AND season = '計' AND subset IS NULL
  AND area_code IN ('10000', '08000')
ORDER BY year, area_code
```

群馬県は2003年産の200,000tから2024年産の271,700tへ、茨城県は87,000tから98,000tへ増えています。群馬県はほとんどが夏秋キャベツ（2024年産は253,700t）で、茨城県は春と冬が中心です。作型ごとに見るときは `season = '計'` を外して `season` で並べます。

## 計と作型を一緒に足さない

1つの品目に `計` と作型の行が並びます。作型を足すと計になるので、品目の年間の量は `season = '計'` だけを見ます。`subset` が入る行は内数なので、品目の量を比べるときは `subset IS NULL` に絞ります。

## 主産県だけを調べる年がある

全都道府県を調べるのは2003・2004・2007・2010・2013・2016・2022年産だけで、それ以外の年産は品目ごとの主産県だけを調べます。調べていない県の値は NULL です（0 ではありません）。そうした年産は都道府県の値を足しても全国になりません。全国の値は全国の行（`area_code = '00000'`）を使ってください。

## 収録範囲の例外

- 2003年産は、2004年産の表に前年産として載る値です
- みずなは2010年産から、グリーンピースは2013年産から、温室メロンは2005年産からです
- やまのいもと加工用トマトは2023年産までです
- しょうがの2004年産は、原典の表の列がずれていて前後の年とつながらないため収録していません
- 原典の「…」「－」「X」「nc」はどれも NULL になり、区別できません

## 補足: 作物統計調査 都道府県別の野菜の作付面積・収穫量・出荷量（crop スキーマ）

| テーブル | 内容 | 主なカラム |
|---------|------|-----------|
| vegetable_production_by_prefecture_annual | 野菜41品目の作付面積・10a当たり収量・収穫量・出荷量。都道府県別・作型別。2003〜2024年産 | year / crop / season / subset / area_code / area_name / prefecture_code / planted_area_ha / yield_kg_per_10a / harvest_t / shipment_t |

農林水産省の作物統計調査 作況調査（野菜）の確報「野菜生産出荷統計」のうち、都道府県別の
作付面積・10a当たり収量・収穫量・出荷量の表です。年産・品目・作型・地域（全国と47都道府県）ごとに1行で、87,492行です。

1品目に `計` と作型（春・夏秋・冬 など）の行が並び、`subset` が入る行は「うち」の内数です。
品目の年間の量は `season = '計' AND subset IS NULL` で見ます。

#### 表の形が年代で違う

e-Stat の表は年代で3通りに分かれます。平成16年産と令和元年産は全品目で1表、平成17〜30年産と令和2年産は
1品目1作型1表（品目と作型は表題にしか無い）、令和3年産以降は1品目1表で作型が項目名の接頭辞に入ります。
地域コードも年代で変わる（茨城が 08000 → 1020、N0001 が関東農政局 → 全国）ので、パイプラインは地域を
名前から当てて標準地域コードを振り直しています。

## 補足: crop.vegetable_production_by_prefecture_annual

収録は2003年産〜2024年産の22年産、87,492行、41品目。
2024年産の全国の収穫量はばれいしょ 2,295,000t、キャベツ 1,294,000t、たまねぎ 1,126,000t の順。
キャベツの収穫量は群馬県が2003年産 200,000t → 2024年産 271,700t、茨城県が 87,000t → 98,000t。
作型を足すと計になる（公表の丸めで全国のキャベツは最大600tずれる）が、計と作型を一緒に合計すると二重に数える。
subset が入る行は「うち」の内訳（トマトのうちミニトマト、レタスのうちサラダ菜 など）で、同じ品目・作型の subset IS NULL の行の内数。
キャベツで値のある都道府県は全国調査の年が47、2024年産が36。
調べていない県が混ざる年産は、都道府県の値を足しても全国にならない。
主産県だけの年産の全国の値は、調べた県の結果から全国分を推計したものなので、全国の値は全国の行（area_code = '00000'）で見る。
原典の「…」（事実不詳・調査を欠く）・「－」（事実のないもの）・「X」（秘匿）・「nc」（計算不能）はどれも NULL になり、区別できない。
2003年産は、2004年産の表に前年産として載る値（2003年産の都道府県別の表は上位5位しか無い）。
やまのいもは2024年産の表が無く2023年産まで、加工用トマトも2023年産まで。
area_code は標準地域コード（5桁、都道府県は XX000）で、population_and_households_by_city_2020・school_health などと同じ体系。
全国農業地域・農政局の行は収録しない。

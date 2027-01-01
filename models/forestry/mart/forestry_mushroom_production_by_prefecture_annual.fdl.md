---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: forestry.mushroom_production_by_prefecture_annual
title:
  ja: 都道府県別のきのこの生産量（特用林産物生産統計調査）
  en: Mushroom production by prefecture (Statistics on Production of Special Forest
    Products)
description:
  ja: '林野庁の特用林産物生産統計調査から、しいたけ・えのきたけ・ぶなしめじ・まつたけなどのきのこの生産量を、都道府県別・年別に2005年から持つテーブルです。


    - production_t は生の重さです。乾しいたけと乾きくらげ類は、生に換算した重さが production_t に、乾燥した重さが dry_weight_t
    に入ります

    - 合計・しいたけ・きくらげ類の行が内訳の行と並びます。足し合わせるときは is_subtotal = false に絞ってください

    - 2018年からは秘匿の値（symbol = ''x''）があり、都道府県を足しても全国にならない品目があります'
  en: 'Production of mushrooms such as shiitake, enokitake, bunashimeji, and matsutake
    from the Statistics on Production of Special Forest Products of the Forestry Agency,
    by prefecture and year since 2005.


    - production_t is the fresh weight. For dried shiitake and dried wood ear, production_t
    has the fresh-weight equivalent and dry_weight_t has the dry weight.

    - Rows for the total, shiitake, and wood ear are in the same column as their breakdown.
    Filter by is_subtotal = false before you add up values.

    - Some values are suppressed from 2018 (symbol = ''x''), so for some items the
    prefectures do not add up to the national value.'
topics:
- e-stat
- 特用林産物生産統計調査
- 特用林産基礎資料
- 林野庁
- 林業
- きのこ
- しいたけ
- まつたけ
- 生産量
- 都道府県
primary_key:
- year
- item
- area_code
sources:
- files-00501004
columns:
- name: year
  title: 年
  description: 暦年（西暦4桁）
- name: item
  title: 品目
  description: きのこの品目（乾しいたけ、生しいたけ、なめこ、えのきたけ など）と、まとまりの 合計・しいたけ・きくらげ類。たもぎたけは2005〜2009年だけで、2010年からは
    その他のきのこ に含まれる
- name: parent_item
  title: 属するまとまり
  description: この品目が属するまとまり（item の値）。合計は NULL
- name: is_subtotal
  title: まとまりの行
  description: true は、ほかの品目を足した行（合計、しいたけ、2010年からのきくらげ類）
- name: area_code
  title: 地域コード
  description: 地域コード（5桁）。00000=全国、XX000=都道府県
- name: area_name
  title: 地域名
  description: 地域名（全国、北海道、青森県 など）
- name: prefecture_code
  title: 都道府県コード
  description: 都道府県コード（2桁）。01=北海道〜47=沖縄県。全国は NULL
  entity: jp.prefecture
- name: production_t
  title: 生産量
  description: 生産量（t、生の重さ）。乾しいたけは乾燥した重さの7倍、乾きくらげ類は10倍で生に換算した公表値
- name: dry_weight_t
  title: 乾燥した重さ
  description: 乾しいたけ・乾きくらげ類の乾燥した重さ（t）。ほかの品目は NULL
- name: symbol
  title: 値が無い理由
  description: 値が無い理由。-=事実のないもの、x=秘匿（調査対象が少なく公表しない）。値がある行は NULL
- name: source_sha256
  title: 元のファイル
  description: この行を作った Excel ファイルの sha256。source_files の sha256 と結合すると、取得した URL と日時を確認できる
---
# きのこの生産量（mushroom_production_by_prefecture_annual）

しいたけ・えのきたけ・ぶなしめじ・まつたけなどの生産量を、都道府県別・年別に2005〜2025年で収録します。1 行が年・品目・地域の組み合わせで、14,880行です。

出典: [林野庁 特用林産物生産統計調査](https://www.e-stat.go.jp/stat-search/files?toukei=00501004)

## 乾しいたけが多い県

```sql
SELECT area_name, dry_weight_t, production_t
FROM e_stat.forestry.mushroom_production_by_prefecture_annual
WHERE year = 2025 AND item = '乾しいたけ' AND prefecture_code IS NOT NULL
ORDER BY dry_weight_t DESC NULLS LAST
```

2025年は大分県の625.1tが最も多く、宮崎県の288.5t、熊本県の177.2tが続きます。全国は1,724.4tです（どれも乾燥した重さ）。

## 生の重さと乾燥した重さ

`production_t` は、どの品目も生の重さです。乾しいたけは乾燥した重さの7倍、乾きくらげ類は10倍で換算した公表値が入ります。乾物としての重さは `dry_weight_t` で見てください。

## 読み方の注意点

- `合計`・`しいたけ`・`きくらげ類`（2010年から）の行は、ほかの品目を足した値です。品目を足すときは `is_subtotal = false` に絞ります
- 2018年から、生産者が少ない県の値は秘匿されています（`symbol = 'x'`）。全国の量は `area_code = '00000'` の行で見てください
- きくらげ類の乾・生の内訳は2010年からです。たもぎたけは2009年までで、2010年からは `その他のきのこ` に含まれます

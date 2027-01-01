---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: forestry.roundwood_production_by_prefecture_annual
title:
  ja: 都道府県別・樹種別の丸太の生産量（木材統計調査 素材生産量）
  en: Roundwood production by prefecture and tree species (Lumber Statistics)
description:
  ja: '農林水産省の木材統計調査から、すぎ・ひのき・からまつなどの丸太（素材）の生産量を、都道府県別・年別に2003年から持つテーブルです。製材用・合板等用・木材チップ用の内訳も列に持ちます。


    - 丸太を伐り出した都道府県の値です。工場のある都道府県の値ではありません

    - 合計・針葉樹の行が樹種の行と並びます。足し合わせるときは is_subtotal = false に絞ってください

    - 薪・炭・しいたけ原木と、燃料用の木材チップにする丸太は含みません'
  en: 'Production of roundwood such as cedar, cypress, and larch from the Lumber Statistics
    of the Ministry of Agriculture, Forestry and Fisheries, by prefecture and year
    since 2003. Columns also give the breakdown into roundwood for sawnwood, plywood
    and other panels, and wood chips.


    - Values are for the prefecture where the roundwood was produced, not where the
    mill is located.

    - Rows for the total and for softwood are in the same column as individual species.
    Filter by is_subtotal = false before you add up values.

    - Firewood, charcoal wood, logs for growing shiitake, and roundwood for fuel chips
    are not included.'
topics:
- e-stat
- 木材統計調査
- 木材需給報告書
- 農林水産省
- 林業
- 素材生産量
- 丸太
- 木材
- すぎ
- ひのき
- 都道府県
primary_key:
- year
- species
- area_code
sources:
- files-00500217
columns:
- name: year
  title: 年
  description: 暦年（西暦4桁）
- name: species
  title: 樹種
  description: あかまつ・くろまつ、すぎ、ひのき、からまつ、えぞまつ・とどまつ、その他の針葉樹、広葉樹 と、まとまりの 合計・針葉樹
- name: parent_species
  title: 属するまとまり
  description: この樹種が属するまとまり（species の値）。合計は NULL
- name: is_subtotal
  title: まとまりの行
  description: true は 合計 と 針葉樹。ほかの樹種を足した値なので、一緒に合計しない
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
- name: production_m3
  title: 生産量
  description: 丸太の生産量（立方メートル）。原典は千立方メートル単位なので、500立方メートル未満は 0 になる
- name: sawnwood_m3
  title: 製材用
  description: production_m3 のうち、柱や板などの製材に使う量（立方メートル）
- name: plywood_m3
  title: 合板等用
  description: production_m3 のうち、合板などに使う量（立方メートル）
- name: wood_chips_m3
  title: 木材チップ用
  description: production_m3 のうち、紙などの原料になる木材チップに使う量（立方メートル）
- name: production_m3_symbol
  title: 生産量の値が無い理由
  description: 値が無い理由。-=事実のないもの、x=秘匿（調査対象が少なく公表しない）。値がある行は NULL
- name: sawnwood_m3_symbol
  title: 製材用の値が無い理由
  description: production_m3_symbol と同じ記号
- name: plywood_m3_symbol
  title: 合板等用の値が無い理由
  description: production_m3_symbol と同じ記号
- name: wood_chips_m3_symbol
  title: 木材チップ用の値が無い理由
  description: production_m3_symbol と同じ記号
- name: source_sha256
  title: 元のファイル
  description: production_m3 を読んだ Excel の sha256（用途別の値は別のファイル）。source_files の sha256
    と結合すると、取得元を確認できる
---
# 木材統計調査の素材生産量（roundwood_production_by_prefecture_annual）

すぎ・ひのき・からまつなどの丸太の生産量を、都道府県別・年別に2003〜2024年で収録します。1 行が年・樹種・地域の組み合わせで、9,504行です。「素材」は、製材・合板・木材チップの原料にする丸太のことです。

出典: [農林水産省 木材統計調査](https://www.e-stat.go.jp/stat-search/files?toukei=00500217)

## すぎの丸太が多い県

```sql
SELECT area_name, production_m3, sawnwood_m3, plywood_m3, wood_chips_m3
FROM e_stat.forestry.roundwood_production_by_prefecture_annual
WHERE year = 2024 AND species = 'すぎ' AND prefecture_code IS NOT NULL
ORDER BY production_m3 DESC NULLS LAST
```

2024年は宮崎県の173.3万立方メートルが最も多く、秋田県の101.5万、大分県の83.5万、岩手県の70.3万が続きます。宮崎県は2003年の95.8万立方メートルから増えています。

## 読み方の注意点

- 値は、丸太を伐り出した都道府県のものです。原典は、工場に入った国産の丸太を、入荷元の都道府県の生産量として数えています
- `合計` と `針葉樹` の行は、ほかの樹種を足した値です。樹種を足すときは `is_subtotal = false` に絞ります
- 原典は千立方メートル単位です。四捨五入のため、用途別や樹種別の値を足しても合計と一致しないことがあります
- 値が NULL のとき、`production_m3_symbol` などの列に理由があります。`-` は生産が無いこと、`x` は秘匿を表します
- 2003年の原典は広葉樹を なら・ぶな・その他 に分けています。ほかの年に無い内訳なので、広葉樹の計だけを収録しています

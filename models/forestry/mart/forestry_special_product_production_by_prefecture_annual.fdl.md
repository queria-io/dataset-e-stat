---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: forestry.special_product_production_by_prefecture_annual
title:
  ja: 都道府県別の山菜・たけのこ・わさび・竹・うるし・木炭などの生産量（特用林産物生産統計調査）
  en: Production of wild plants, bamboo shoots, wasabi, bamboo, lacquer, charcoal,
    and more by prefecture
description:
  ja: '林野庁の特用林産物生産統計調査から、山菜・たけのこ・わさび・薬草・竹・桐・うるし・木炭などの生産量を、都道府県別・年別に2005年から持つテーブルです。


    - 品目の量は subset IS NULL の行です。人工・天然や用途などの内訳の行が、同じ品目に並びます

    - 単位は品目によって違います（t・kg・m3・千束 など）。unit を確かめ、単位の違う品目を足さないでください

    - わさび・竹・桐・木炭には、種類の行と合計の行（is_subtotal = true）があります'
  en: 'Production of edible wild plants, bamboo shoots, wasabi, medicinal plants,
    bamboo, paulownia, lacquer, charcoal, and more from the Statistics on Production
    of Special Forest Products of the Forestry Agency, by prefecture and year since
    2005.


    - Rows with subset IS NULL have the quantity of an item. Breakdown rows, such
    as cultivated or wild and use, are listed under the same item.

    - Units differ by item (t, kg, m3, thousand bundles, and so on). Check unit, and
    do not add up items with different units.

    - Wasabi, bamboo, paulownia, and charcoal have rows for each type and a row for
    the total (is_subtotal = true).'
topics:
- e-stat
- 特用林産物生産統計調査
- 特用林産基礎資料
- 林野庁
- 林業
- 山菜
- たけのこ
- わさび
- 竹
- うるし
- 木炭
- 都道府県
sources:
- files-00501004
columns:
- name: year
  title: 年
  description: 年（西暦4桁）
- name: category
  title: 分類
  description: たけのこ・山菜、わさび、薬草、竹、桐、うるし・木ろうなど、木炭 のどれか
- name: item
  title: 品目
  description: 品目（わらび、たけのこ、水わさび、もうそうちく、生うるし、白炭 など）。わさび・竹・桐・木炭は、種類を足した合計の行もある
- name: parent_item
  title: 属する合計
  description: この品目を足し込む合計の品目（水わさびなら わさび）。合計の無い品目と、合計の行は NULL
- name: is_subtotal
  title: 合計の行
  description: true は、種類を足した行（わさび、竹、桐、木炭）
- name: subset
  title: うち内訳
  description: 同じ品目の内訳。山菜と薬草は人工・天然、わさびは根茎・葉柄、木炭は用途（工業用・燃料用 など）。品目全体の行は NULL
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
- name: production
  title: 生産量
  description: 生産量。単位は unit の列。値が無いときは NULL
- name: unit
  title: 単位
  description: t、kg（生うるし）、kL（つばき油）、m3（桐）、千束（竹）、千本（2009年までのしきみ・さかき）
- name: symbol
  title: 値が無い理由
  description: -=事実のないもの、x=秘匿（調査対象が少なく公表しない）、…=調べていない・不明、空欄=原典のセルが空。値がある行は NULL
- name: source_sha256
  title: 元のファイル
  description: この行を作った Excel ファイルの sha256。source_files の sha256 と結合すると、取得した URL と日時を確認できる
---
# 山菜・わさび・竹・うるし・木炭などの生産量（special_product_production_by_prefecture_annual）

きのこ以外の特用林産物の生産量を、都道府県別・年別に2005〜2025年で収録します。98,688行です。きのこは `mushroom_production_by_prefecture_annual` にあります。

| 分類（category） | 品目 | 単位 | 内訳（subset） |
| --- | --- | --- | --- |
| たけのこ・山菜 | たけのこ、ねまがりたけ、わらび、たらのめ、ふき、ふきのとう、こしあぶら など | t | 山菜は人工・天然 |
| わさび | わさび（合計）、水わさび、畑わさび | t | 根茎・葉柄 |
| 薬草 | おうれん、きはだ皮、がじゅつ、くろもじ、げんのしょうこ | t | 人工・天然 |
| 竹 | 竹（合計）、まだけ、もうそうちく など | 千束 | なし |
| 桐 | 桐（合計）、日本桐、その他の桐 | m3 | なし |
| うるし・木ろうなど | 生うるし、木ろう、つばき油、竹皮、しきみ、さかき | 品目ごとに違う | なし |
| 木炭 | 木炭（合計）、白炭、黒炭、竹炭、粉炭 | t | 用途 |

出典: [林野庁 特用林産物生産統計調査](https://www.e-stat.go.jp/stat-search/files?toukei=00501004)

## わさびの生産が多い県

```sql
SELECT area_name, production, unit
FROM e_stat.forestry.special_product_production_by_prefecture_annual
WHERE year = 2025 AND item = 'わさび' AND subset IS NULL AND prefecture_code IS NOT NULL
ORDER BY production DESC NULLS LAST
```

2025年は長野県の651.2tが最も多く、静岡県の428.0t、岩手県の230.0tが続きます。

## 品目の量は subset IS NULL の行で見る

内訳の行は、品目全体の量に含まれる分です。品目の量は `subset IS NULL` に絞ります。わさび・竹・桐・木炭を種類ごとに足すときは、`is_subtotal = false` にも絞ります。

## 品目や単位が変わった年

- 山菜は2010年に品目が変わりました。うど、あざみ、さんしょう、じねんじょ、またたび、その他の山菜は2009年までです。ふきのとう、うわばみそう、くさそてつ、こしあぶら、もみじがさは2010年からです
- ぜんまいは、2009年までは「ぜんまい」、2010年からは「乾ぜんまい」という見出しで公表されています
- しきみとさかきは、2009年までは千本、2010年からは t です
- はちくは2023年からです
- 木炭の用途は、2009年までは「土改材等」、2010年からは「農業用」という区分があります
- わさびの合計（根茎と葉柄を足した量）は2008年からです。2005〜2007年は根茎と葉柄の行だけがあります

## 値の注意点

- 秘匿（`symbol = 'x'`）のある品目は、都道府県を足しても全国になりません。全国の量は `area_code = '00000'` の行で見てください
- ふきの「人工」は、2010年から農林水産省の野菜の統計の値です。都道府県別の値が無い県があり、多くの年で全国が都道府県の合計より670〜3,970t多くなります。2025年の「人工」には、2024年産の値が参考として載っています
- 原典の内訳が品目全体と合わない行があります（2016年の栃木県の黒炭、2016年の長野県のわらび、2008年の奈良県のその他の山菜、2019年の広島県のふき など）。原典の値のまま収録しています
- 栽培面積、新植の本数、出荷量は収録していません。くりとぎんなんも、抜ける年が多いため収録していません

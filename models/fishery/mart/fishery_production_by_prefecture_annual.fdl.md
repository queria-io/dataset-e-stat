---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: fishery.production_by_prefecture_annual
title:
  ja: 都道府県別・魚種別の漁獲量と養殖の収獲量（漁業・養殖業生産統計）
  en: Fishery catch and aquaculture harvest by prefecture and species (Fishery and
    Aquaculture Production Statistics)
description:
  ja: '農林水産省の漁業・養殖業生産統計から、魚・貝・海藻などの漁獲量と養殖の収獲量を、都道府県別・年別に持つテーブルです。海面漁業は1956年から、養殖と内水面漁業は2003年からです。魚種の分け方が変わった年は、ガイドに記載しています。


    - 漁獲と養殖は sector で分かれています。sector を絞ってから使ってください

    - 合計とまとまり（魚類、まぐろ類 など）の行が魚種の行と並びます。足し合わせるときは is_subtotal = false に絞ってください

    - 秘匿や調査していない値は NULL で、理由は symbol にあります。このため、都道府県を足しても全国にならない魚種があります'
  en: 'Fishery catch and aquaculture harvest of fish, shellfish, seaweed, and other
    species from the Fishery and Aquaculture Production Statistics of the Ministry
    of Agriculture, Forestry and Fisheries, by prefecture and year. Marine fisheries
    start in 1956. Marine aquaculture, inland water fisheries, and inland water aquaculture
    start in 2003. The species classification changes over the years, and the guide
    lists when it changed.


    - Catch and aquaculture are separated by sector, so filter by sector before you
    use the table.

    - Rows for totals and groups (such as fish and tunas) are in the same column as
    individual species. Filter by is_subtotal = false before you add up values.

    - Suppressed values and values not surveyed are NULL, with the reason in symbol.
    For some species, the prefectures therefore do not add up to the national value.'
topics:
- e-stat
- 漁業・養殖業生産統計
- 海面漁業生産統計調査
- 内水面漁業生産統計調査
- 農林水産省
- 水産業
- 漁業
- 養殖
- 漁獲量
- 収獲量
- 魚種
- 水産物
- 都道府県
primary_key:
- sector
- year
- species
- area_code
sources:
- files-00500216
columns:
- name: sector
  title: 部門
  description: 海面漁業・海面養殖業・内水面漁業・内水面養殖業 のどれか。内水面は川と湖沼
- name: year
  title: 年
  description: 年（西暦4桁）
- name: species
  title: 魚種
  description: 魚種（さんま、まだい、ほたてがい など）。合計・魚類・まぐろ類 などのまとまりの行もある。原典の「計」「その他」は、「まぐろ類」「その他のまぐろ類」のようにまとまりの名前を付けた
- name: parent_species
  title: 属するまとまり
  description: この魚種が属する、その年の表にある一番近いまとまり（species の値）。合計は NULL
- name: is_subtotal
  title: まとまりの行
  description: true は、内訳の魚種を持つまとまりの行（合計、魚類、まぐろ類 など）。その年の表に内訳があるかで決まる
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
  description: 漁獲量または養殖の収獲量（t）。真珠と淡水真珠は kg の公表値を t に換算した。値が無いときは NULL
- name: symbol
  title: 値が無い理由
  description: 値が無い理由。-=事実のないもの、x=秘匿（調査対象が少なく公表しない）、…=調べていない・不明。値がある行は NULL
- name: source_sha256
  title: 元のファイル
  description: この行を作った Excel ファイルの sha256。source_files の sha256 と結合すると、取得した URL と日時を確認できる
---
# 漁業・養殖業生産統計（production_by_prefecture_annual）

さんま・まだい・ほたてがい・こんぶ類などの漁獲量と養殖の収獲量を、都道府県別・年別に収録します。

| 部門（sector） | 収録する年 | 地域 |
| --- | --- | --- |
| 海面漁業 | 1956〜2024年 | 全国と、海のある39都道府県 |
| 海面養殖業 | 2003〜2024年 | 全国と、海のある39都道府県 |
| 内水面漁業（川と湖沼） | 2003〜2024年 | 全国と47都道府県 |
| 内水面養殖業 | 2003〜2024年 | 全国と47都道府県 |

出典: [農林水産省 海面漁業生産統計調査](https://www.e-stat.go.jp/stat-search/files?toukei=00500216)（内水面漁業生産統計調査の表も同じページに載っています）

## さんまの漁獲量の移り変わり

```sql
SELECT year, area_name, production_t
FROM e_stat.fishery.production_by_prefecture_annual
WHERE sector = '海面漁業' AND species = 'さんま'
  AND area_name IN ('全国', '北海道')
ORDER BY year, area_code
```

全国のさんまの漁獲量は、2000年の216,471tから2024年の39,335tに減りました。北海道は124,465tから13,653tに減りました。

## まだいの養殖が多い県

```sql
SELECT area_name, production_t
FROM e_stat.fishery.production_by_prefecture_annual
WHERE sector = '海面養殖業' AND species = 'まだい' AND year = 2024
  AND prefecture_code IS NOT NULL
ORDER BY production_t DESC NULLS LAST
```

2024年は愛媛県の39,114tが最も多く、熊本県の10,717t、高知県の7,070tが続きます。全国は68,439tです。

## まとまりの行を一緒に足さない

`species` には、魚種の行と、合計・魚類・まぐろ類などのまとまりの行が並びます。魚種を足すときは `is_subtotal = false` に絞ります。`parent_species` は、その魚種が属するまとまりです。

## 値が無い行

`production_t` が NULL の行は、`symbol` に理由があります。`-` は漁獲が無いこと、`x` は秘匿、`…` は調べていないことを表します。秘匿がある魚種は、都道府県を足しても全国になりません。全国の量は `area_code = '00000'` の行で見てください。

## 魚種の分け方が変わった年

原典の注記にある主な変更です。長い期間を比べるときに確認してください。

- 1995年: このしろ、あなご類、いさき、あまだい類、ふぐ類、べにずわいがに、ひじき などを「その他」から分けました。くろまぐろは、1994年までみなみまぐろを含み、1995年からめじを含みます
- 2007年: めぬけ類、にべ・ぐち類、とびうお類、ぼら類 などを「その他の魚類」に、はまぐり類、うばがい（ほっき）などを「その他の貝類」に、わかめ類、ひじき、てんぐさ類を「その他の海藻類」に含めました
- 2019年: 「くろだい・へだい」と「ちだい・きだい」を、それぞれ2つの魚種に分けました
- 遠洋漁業などで日本海の外で獲ったするめいかは「その他のいか類」に含まれます。あかいかは、1983〜1989年は いか釣といか流し網の内数です

## 原典の値の注意点

- 1956〜1963年の海面漁業の全国は、一般の海面漁業と外洋漁業の合計です。都道府県を足した値より多くなります
- 1956〜1967年の海面漁業のかれい類は、茨城県と新潟県、千葉県と富山県、東京都と石川県、神奈川県と福井県の値が、原典の長期累年統計で入れ替わっていると判断し、この8都県の「かれい類」と「ひらめ・かれい類」の行を収録していません。魚類の内訳の合計が、2つの県で同じ量だけ逆にずれています
- 2011年の海面漁業・海面養殖業は、東日本大震災でデータが失われた岩手県・宮城県・福島県の調査対象を含みません
- 内水面漁業は、毎年は主な川と湖沼だけを調べます。2006年からは、釣りなどのレクリエーションで獲った量を含みません
- 内水面養殖業の全国の合計は、2004〜2006年は「その他の魚類」を含みません
- 内水面漁業の2003〜2005年は、「貝類」と「その他の水産動物類」の内訳がしじみとえび類だけです。残りの量は、まとまりの行から引くと求められます
- ばらのり（海面養殖業）は、2024年から原典の見出しが「ばらのり(生重量)」に変わったため、別の魚種にしています

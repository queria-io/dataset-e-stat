---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: census.commuting_flows_by_city
title:
  ja: 常住地から従業地・通学地への通勤・通学流動（令和2年国勢調査）
  en: Commuting and school flows from residence (2020 Population Census)
description:
  ja: '令和2年国勢調査の、常住地（全国・都道府県・市区町村）から従業地・通学地の都道府県への通勤・通学者数を持つテーブルです。


    - 自宅外で従業・通学する人だけを数えます。従業地・通学地は都道府県までです

    - 総数（destination_area_level = ''total''）と内訳が同じ列に並ぶので、絞らずに合計すると2倍になります

    - area_code は標準地域コード（5桁）で、6桁の全国地方公共団体コードとは別体系です'
  en: 'The number of commuters and students from the place of residence (nation, prefecture,
    or municipality) to the prefecture of the place of work or school, from the 2020
    Population Census.


    - Only people who work or attend school outside their homes are counted. The place
    of work or school is given only down to the prefecture.

    - The total (destination_area_level = ''total'') and its breakdown are in the
    same column, so summing without filtering doubles the count.

    - area_code is the standard area code (5 digits), a different system from the
    6-digit national local government code.'
topics:
- e-stat
- 国勢調査
- 通勤
- 通学
- 流動
- OD
- 市区町村
- 都道府県
- 昼間人口
temporal_coverage:
  start: '2020'
  end: '2020'
primary_key:
- area_code
- destination_area
- sex_code
sources:
- id: statistics-00200521
  url: https://www.e-stat.go.jp/statistics/00200521
columns:
- name: area_code
  title:
    ja: 常住地の標準地域コード（5桁）
    en: Standard area code of place of usual residence (5 digits)
  description:
    ja: 常住地（住んでいる場所）の標準地域コード。全国は 00000、都道府県は 13000 のように市区町村部が 000。population_and_households_by_city_2020
      の area_code と同じ体系で、そちらの部分集合（2000年市区町村の再掲を除いた1,965地域）
    en: Standard area code of the place of usual residence (where one lives). Nationwide
      is 00000; prefectures have 000 as the municipality part, like 13000. Same scheme
      as area_code in population_and_households_by_city_2020, and a subset of it (1,965
      areas, excluding the regrouped year-2000 municipalities)
  entity: jp.city
- name: area_name
  title:
    ja: 常住地名
    en: Name of place of usual residence
  description:
    ja: 常住地の名称（全国／東京都／特別区部／千代田区／札幌市／札幌市中央区 など）
    en: Name of the place of usual residence ("全国" (nationwide) / "東京都" (Tokyo) /
      "特別区部" (special ward area) / "千代田区" (Chiyoda City) / "札幌市" (Sapporo City) /
      "札幌市中央区" (Chuo Ward, Sapporo), etc.)
- name: area_level
  title:
    ja: 常住地の粒度
    en: Granularity of place of usual residence
  description:
    ja: area_code の粒度。national=全国（1）、prefecture=都道府県（47）、city=市・特別区部（793）、ward=政令指定都市の区と特別区（198）、town_village=町村（926）。日本全域をちょうど1回覆うのは
      prefecture だけ、または city と town_village の組だけで、どちらも従業地・通学地ごとの合計が全国行に一致する。ward は
      city の内訳で、足すと二重に数える
    en: Granularity of area_code. national=whole country (1), prefecture=prefecture
      (47), city=city and the special ward area (793), ward=ward of a designated city
      and special ward (198), town_village=town and village (926). Only prefecture,
      or only the combination of city and town_village, covers all of Japan exactly
      once; in either case the total for each place of work or schooling matches the
      national row. ward is a breakdown of city, and adding it counts twice
- name: parent_area
  title:
    ja: 上位地域の標準地域コード
    en: Standard area code of the parent area
  description:
    ja: 常住地の1つ上の階層の area_code。都道府県の親は全国、市・町村の親は都道府県、政令指定都市の区の親はその市、特別区の親は特別区部（13100）。全国は
      NULL
    en: area_code of the level one above the place of usual residence. The parent
      of a prefecture is nationwide, of a city, town, or village the prefecture, of
      a designated city ward the city, and of a special ward the special ward area
      (13100). NULL for nationwide
- name: destination_area
  title:
    ja: 従業地・通学地のコード（5桁）
    en: Code of place of work or school (5 digits)
  description:
    ja: 従業地・通学地のコード。00000=総数、47都道府県は 13000 のように市区町村部が 000、99998=従業・通学市区町村「不詳・外国」、99999=従業地・通学地「不詳」。原典は市区町村まで持つが、この表は都道府県までに絞っている
    en: Code for place of work or schooling. 00000=total, the 47 prefectures have
      000 as the municipality part, like 13000, 99998=municipality of work or school
      "不詳・外国" (unknown or foreign), 99999=place of work or schooling "不詳" (unknown).
      The source data goes down to municipalities, but this table is limited to prefectures
- name: destination_area_name
  title:
    ja: 従業地・通学地名
    en: Name of place of work or school
  description:
    ja: destination_area に対応する名称（総数／東京都／従業・通学市区町村「不詳・外国」／従業地・通学地「不詳」 など）
    en: 'Name corresponding to destination_area ("総数" (total) / "東京都" (Tokyo) / "従業・通学市区町村「不詳・外国"」
      (municipality of work or schooling: unknown or foreign) / "従業地・通学地「不詳"」 (place
      of work or schooling: unknown), etc.)'
- name: destination_area_level
  title:
    ja: 従業地・通学地の粒度
    en: Granularity of place of work or school
  description:
    ja: destination_area の粒度。total=総数（1区分）、prefecture=都道府県（47区分）、unknown=不詳2区分（99998・99999）。total
      の値は prefecture と unknown の和に等しく、全1,965地域・男女3区分で成り立つ。絞らずに合計すると2倍になる
    en: Granularity of destination_area. total=total (1 category), prefecture=prefecture
      (47 categories), unknown=2 unknown categories (99998, 99999). The value of total
      equals the sum of prefecture and unknown, and this holds for all 1,965 areas
      and 3 sex categories. Summing without filtering doubles the figure
- name: sex_code
  title:
    ja: 男女コード
    en: Sex code
  description:
    ja: 男女のコード。0=総数、1=男、2=女。同じ常住地・同じ従業地・通学地で 男 + 女 = 総数 が全行で成り立つため、絞らずに合計すると2倍になる
    en: Sex code. 0=total, 1=male, 2=female. male + female = total holds in all rows
      for the same usual residence and place of work or schooling, so summing without
      filtering doubles the value
- name: sex
  title:
    ja: 男女
    en: Sex
  description:
    ja: sex_code に対応する区分名（総数／男／女）
    en: Category name corresponding to sex_code (total / male / female)
- name: unit
  title:
    ja: 単位
    en: Unit
  description:
    ja: 単位。この表では常に「人」
    en: Unit. Always "人" (persons) in this table
- name: value
  title:
    ja: 通勤者・通学者数
    en: Number of commuters to work and school
  description:
    ja: 通勤者・通学者数（人）。2020年10月1日現在。自宅外で従業・通学する人が対象で、自宅で従業する人と従業も通学もしていない人は含まない。原典が「-」の組み合わせは
      NULL で、294,750行のうち175,672行。その常住地からその従業地・通学地へ通う人がいない（0人）ことを表す
    en: Number of commuters to work and school (persons). As of October 1, 2020. Covers
      people who work or attend school away from home; does not include people who
      work at home or who neither work nor attend school. Combinations that are "-"
      in the original are NULL, 175,672 of 294,750 rows. This means that no one (0
      persons) commutes from that usual residence to that place of work or school
---
# 令和2年国勢調査 従業地・通学地集計（census スキーマ）

市区町村・都道府県の単位で、昼夜間人口と通勤・通学の流動を持つ2つのテーブルです。[市区町村別 基本集計](census_population_and_households_by_city_2020.fdl.md)と[就業状態等基本集計](census_population_by_labor_status_and_city.fdl.md)が「どこに住んでいるか」を扱うのに対し、こちらは「どこに住む人がどこへ従業・通学しているか」を扱います。昼間にどれだけ人が集まる街かを見たいとき、通勤・通学の行き先を見たいときに使います。

| テーブル | 内容 | 区分の列 | 値 |
|---------|------|---------|----|
| daytime_population_by_city | 男女・常住地／従業地・通学地別 人口 | location_code / location | 人口 |
| commuting_flows_by_city | 常住地 → 従業地・通学地（都道府県）別 通勤者・通学者数 | destination_area / destination_area_name | 通勤者・通学者数 |

どちらも縦持ちで、`daytime_population_by_city` が 112,005行（1,965地域 × 男女3 × 常住地従業地19区分）、`commuting_flows_by_city` が 294,750行（常住地1,965 × 従業地・通学地50 × 男女3）です。年齢は総数のみで、年齢階級別の内訳は含みません。

出典: [令和2年国勢調査 従業地・通学地による人口・就業状態等集計](https://www.e-stat.go.jp/statistics/00200521)（第1-1-1表・第6-1表）

## 粒度を混ぜると二重に数える

`area_code` は [市区町村別 基本集計](census_population_and_households_by_city_2020.fdl.md) と同じ標準地域コード（5桁）で、そこから2000年（平成12年）市区町村の再掲を除いた1,965地域です。`commuting_flows_by_city` では `area_code` が常住地を指します。粒度は `area_level` で判別します。

| area_level | 内容 | 地域数 | 夜間人口の合計 |
|-----------|------|-------:|--------------:|
| national | 全国 | 1 | 126,146,099 |
| prefecture | 都道府県 | 47 | 126,146,099 |
| city | 市・特別区部 | 793 | 115,757,942 |
| town_village | 町村 | 926 | 10,388,157 |
| ward | 政令指定都市の区・特別区 | 198 | 37,532,334 |

日本全域をちょうど1回覆うのは `prefecture` だけ、または `city` と `town_village` の組だけです。東京23区が `city` ではなく `ward` に入る点も基本集計と同じで、`city` に入るのは23区をまとめた「特別区部」（`13100`）1行です。

## 夜間人口と昼間人口が同じ列に並ぶ

`daytime_population_by_city` は、夜間人口（常住地による人口）側と昼間人口（従業地・通学地による人口）側が同じ列に縦に並びます。どちら側かは `population_base`、階層の深さは `location_level` に出ています。

| location_code | location | level | population_base |
|--------------|----------|------:|-----------------|
| 0 | 常住地による人口（夜間人口） | 1 | nighttime |
| 001 | 従業も通学もしていない | 2 | nighttime |
| 002 | 自市区町村で従業・通学 | 2 | nighttime |
| 0021 / 0022 | 自宅で従業 / 自宅外の自市区町村で従業・通学 | 3 | nighttime |
| 003 | 他市区町村で従業・通学 | 2 | nighttime |
| 0031 / 0032 / 0033 / 0034 | 自市内他区 / 県内他市町村 / 他県 / 従業・通学市区町村「不詳・外国」 | 3 | nighttime |
| 004 | 従業地・通学地「不詳」 | 2 | nighttime |
| 0R1 | （再掲）流出人口 | 2 | nighttime |
| 1 | 従業地・通学地による人口（昼間人口） | 1 | daytime |
| 101 | うち他市区町村に常住 | 2 | daytime |
| 1011 / 1012 / 1013 | 自市内他区 / 県内他市町村 / 他県に常住 | 3 | daytime |
| 102 | うち従業地・通学地「不詳」等で当地に常住している者 | 2 | daytime |
| 1R1 | （再掲）流入人口 | 2 | daytime |

夜間人口の合計に使えるのは `location_level = 2 AND population_base = 'nighttime' AND NOT is_reprint` の4区分（`001` / `002` / `003` / `004`）で、その和が夜間人口に一致します。`population_base` を落とすと昼間人口側の `101` と `102` が混ざります。男女（`sex_code`）も総数・男・女が同じ列に並ぶので、併せて絞ります。

```sql
-- 昼間人口の多い区（政令指定都市の区・特別区）
SELECT area_name, value AS daytime_population
FROM e_stat.census.daytime_population_by_city
WHERE sex_code = '0' AND location_code = '1' AND area_level = 'ward'
ORDER BY value DESC
LIMIT 10
```

## 昼夜間人口比率は自分で割る

昼夜間人口比率は昼間人口 ÷ 夜間人口 × 100 です。原典の第1-1-2表の公表値と一致するので、比率の表は別に持っていません（千代田区は 903,780 ÷ 66,680 × 100 = 1355.39892）。

```sql
-- 昼夜間人口比率の高い市区町村
SELECT
    area_code,
    area_name,
    MAX(value) FILTER (WHERE location_code = '0') AS nighttime_population,
    MAX(value) FILTER (WHERE location_code = '1') AS daytime_population,
    ROUND(
        MAX(value) FILTER (WHERE location_code = '1') * 100.0
        / MAX(value) FILTER (WHERE location_code = '0'), 1
    ) AS daytime_ratio
FROM e_stat.census.daytime_population_by_city
WHERE sex_code = '0' AND area_level IN ('city', 'town_village')
GROUP BY area_code, area_name
ORDER BY daytime_ratio DESC
LIMIT 10
```

## 流出人口・流入人口が指す範囲は粒度で変わる

`0R1`（再掲）流出人口と `1R1`（再掲）流入人口は `location_level` が大区分と同じ 2 ですが、他の区分の一部を足し直した再掲なので、一緒に合計すると二重に数えます。`is_reprint` で分けてあります。

どこまでを地域の外とみなすかは `area_level` で変わります。

| area_level | 流出人口 | 流入人口 |
|-----------|---------|---------|
| ward / town_village / 政令指定都市以外の city | 0031 + 0032 + 0033 | 101（= 1011 + 1012 + 1013） |
| 政令指定都市・特別区部 | 0032 + 0033 | 1012 + 1013 |
| prefecture | 0033 | 1013 |
| national | NULL | NULL |

粒度によらず成り立つのは次の恒等式で、全1,965地域・男女3区分で確認しています。

```
昼間人口 = 夜間人口 − 流出人口 + 流入人口
```

## 通勤・通学の行き先

`commuting_flows_by_city` は1行が「常住地 → 従業地・通学地」1組にあたる OD（起終点）行列です。従業地・通学地は都道府県までで、市区町村どうしの流動は含みません。

`destination_area_level` は `total`（総数1区分）・`prefecture`（都道府県47区分）・`unknown`（従業・通学市区町村「不詳・外国」`99998` と従業地・通学地「不詳」`99999`）の3つです。`total` の値は `prefecture` と `unknown` の和に等しいので、絞らずに合計すると2倍になります。

```sql
-- 東京都へ通勤・通学する人が多い都外の市区町村
SELECT area_code, area_name, value AS commuters_to_tokyo
FROM e_stat.census.commuting_flows_by_city
WHERE destination_area = '13000'
  AND sex_code = '0'
  AND area_level IN ('city', 'town_village')
  AND area_code NOT LIKE '13%'
ORDER BY value DESC NULLS LAST
LIMIT 10
```

常住地と同じ都道府県のセルには、自市区町村内で従業・通学する人（自宅外）も入ります。「県外へ出る人」を数えるには、`destination_area` が常住地の都道府県コードと違う行だけを取ります。

```sql
-- 県外で従業・通学する人の割合（市区町村）
SELECT
    area_code,
    area_name,
    SUM(value) FILTER (WHERE destination_area <> LEFT(area_code, 2) || '000'
                         AND destination_area_level = 'prefecture')
        / MAX(value) FILTER (WHERE destination_area_level = 'total') AS outbound_share
FROM e_stat.census.commuting_flows_by_city
WHERE sex_code = '0' AND area_level IN ('city', 'town_village')
GROUP BY area_code, area_name
ORDER BY outbound_share DESC
LIMIT 10
```

## 2つのテーブルをつなぐ

`commuting_flows_by_city` が数えているのは自宅外で従業・通学する人だけで、自宅で従業する人（`0021`）と従業も通学もしていない人（`001`）は含みません。母集団は次の関係でつながります（全1,965地域・男女3区分で成立）。

```
flow の総数 − flow の従業地・通学地「不詳」（99999）
  = daytime の 自宅外の自市区町村で従業・通学（0022） + 他市区町村で従業・通学（003）
flow の従業・通学市区町村「不詳・外国」（99998） = daytime の同区分（0034）
```

## 収録の範囲と欠測

年齢は総数のみです。年齢階級別（5歳階級）の従業地・通学地は原典にはありますが、このテーブルには含みません。従業地・通学地の市区町村どうしの流動も原典にはありますが、含みません。

原典が「-」の区分は NULL です。`daytime_population_by_city` は112,005行のうち11,360行、`commuting_flows_by_city` は294,750行のうち175,672行が NULL で、いずれも該当者がいない（0人）ことを表します。

## 他のテーブルとつなぐ

`area_code` は標準地域コード（5桁）です。`population_and_households_by_city_2020` の `area_code`、`soumu.code.municipalities` の `area_code`、`census_small_area_*` の市区町村行、`boundary.small_area_boundaries` の `key_code` の上位5桁と同じ体系です。

```sql
-- 人口10万人以上の市区町村で、昼夜間人口比率の高い順
SELECT
    m.area_name,
    m.population,
    d.daytime_ratio
FROM e_stat.census.population_and_households_by_city_2020 m
JOIN (
    SELECT
        area_code,
        MAX(value) FILTER (WHERE location_code = '1') * 100.0
            / MAX(value) FILTER (WHERE location_code = '0') AS daytime_ratio
    FROM e_stat.census.daytime_population_by_city
    WHERE sex_code = '0'
    GROUP BY area_code
) d USING (area_code)
WHERE m.area_level IN ('city', 'town_village') AND m.population >= 100000
ORDER BY d.daytime_ratio DESC
LIMIT 10
```

公的統計として昼間人口が公表されているのは、このテーブルの市区町村までです。

`lg_code` や `address_br` が使う全国地方公共団体コードは6桁で、末尾にチェックデジットが付く別の体系です。結合するときは桁と体系を揃えてください。

## 補足: 国勢調査 昼夜間人口と通勤・通学流動（census スキーマ）

令和2年国勢調査 従業地・通学地による人口・就業状態等集計から、市区町村・都道府県の粒度で
昼夜間人口と通勤・通学の流動を取った2表です。どちらも縦持ちで、年齢は総数のみです。

#### 昼夜間人口

昼間人口 = 夜間人口 − 流出人口 + 流入人口 が全1,965地域・男女3区分で成り立ちます。
流出人口・流入人口（is_reprint = true の2区分）が指す範囲は area_level で変わります。
市区町村（区・町村・政令指定都市以外の市）は自市内他区・県内他市町村・他県の3区分の和、
政令指定都市と特別区部は県内他市町村・他県の2区分の和、都道府県は他県のみ、全国は NULL です。

## 補足: census.commuting_flows_by_city

令和2年国勢調査 従業地・通学地による人口・就業状態等集計から、常住地（全国・都道府県・市区町村）ごとに、従業地・通学地がどの都道府県かで分けた通勤者・通学者数を集計した表。
destination_area_level = 'total'（総数）の値は、47都道府県と不詳2区分（従業・通学市区町村「不詳・外国」／従業地・通学地「不詳」）の和に等しい。
area_code（常住地）は全国（00000）・都道府県・市・特別区部・政令指定都市の区・特別区・町村が同じ列に縦に並ぶ。
日本全域をちょうど1回覆うのは area_level = 'prefecture' かarea_level IN ('city', 'town_village') のいずれかで、どちらも従業地・通学地ごとの合計が全国行と一致する（総数で 65,849,159）。

## 補足: census.daytime_population_by_city

1地域につき 男女3区分 × 常住地従業地19区分 = 57行の縦持ちで、地域は1,965。
population_base が夜間（nighttime）と昼間（daytime）の別、location_level が階層の深さを表す。
夜間人口 = 従業も通学もしていない + 自市区町村で従業・通学 + 他市区町村で従業・通学 +従業地・通学地「不詳」で、この4区分は location_level = 2 かつ population_base = 'nighttime'かつ is_reprint = false で取れる。
「他市区町村で従業・通学」から従業・通学市区町村「不詳・外国」を除いたものにあたるが、どこまでを外とみなすかが粒度ごとに違う。
常住地から従業地・通学地への流動そのものは commuting_flows_by_city にある。

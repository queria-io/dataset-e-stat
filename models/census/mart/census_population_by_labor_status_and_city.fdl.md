---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: census.population_by_labor_status_and_city
title:
  ja: 市区町村別 労働力状態別人口（令和2年国勢調査）
  en: Population by labor force status and municipality (2020 Population Census)
description:
  ja: '令和2年国勢調査の、全国・都道府県・市区町村ごとの15歳以上人口を、男女別・労働力状態別に持つテーブルです。


    - 合計に使えるのは labor_status_level = 1 かつ labor_status_code <> ''0'' の3行です

    - 全国・都道府県・市区町村などの行が同じ列に並ぶので、area_level で1つの粒度に絞ってから合計してください

    - area_code は標準地域コード（5桁）で、6桁の全国地方公共団体コードとは別体系です'
  en: 'The population aged 15 and over in the nation, prefectures, and municipalities
    in the 2020 Population Census, by sex and labor force status.


    - The 3 rows you can use for totals are those with labor_status_level = 1 and
    labor_status_code <> ''0''.

    - Rows for the nation, prefectures, municipalities, and others are in the same
    columns, so filter to one granularity with area_level before you sum.

    - area_code is the standard area code (5 digits), a different system from the
    6-digit national local government code.'
topics:
- e-stat
- 国勢調査
- 市区町村
- 都道府県
- 労働力
- 就業者
- 完全失業者
- 非労働力人口
temporal_coverage:
  start: '2020'
  end: '2020'
primary_key:
- area_code
- sex_code
- labor_status_code
sources:
- statistics-00200521
columns:
- name: area_code
  title:
    ja: 標準地域コード（5桁）
    en: Standard area code (5 digits)
  description:
    ja: 標準地域コード。全国は 00000、都道府県は 13000 のように市区町村部が 000。population_and_households_by_city_2020
      の area_code と同じ体系で、そちらの部分集合（2000年市区町村の再掲を除いた1,965地域）
    en: Standard area code. 00000 for the whole country; prefectures have 000 in the
      municipality part, like 13000. Same system as area_code in population_and_households_by_city_2020
      and a subset of it (1,965 areas excluding the also-counted municipalities as
      of 2000)
  entity: jp.city
- name: area_name
  title:
    ja: 地域名
    en: Area name
  description:
    ja: 地域の名称（全国／東京都／特別区部／千代田区／札幌市／札幌市中央区 など）
    en: Name of the area ("全国" (nationwide) / "東京都" (Tokyo) / "特別区部" (special ward
      area) / "千代田区" (Chiyoda City) / "札幌市" (Sapporo City) / "札幌市中央区" (Chuo Ward,
      Sapporo), etc.)
- name: area_level
  title:
    ja: 地域の粒度
    en: Area granularity
  description:
    ja: 'area_code の粒度。national=全国（1）、prefecture=都道府県（47）、city=市・特別区部（793）、ward=政令指定都市の区と特別区（198）、town_village=町村（926）。日本全域をちょうど1回覆うのは
      prefecture だけ、または city と town_village の組だけで、どちらも15歳以上人口の合計が全国の 108,258,569 に一致する。ward
      は city の内訳（例: 千代田区は特別区部の内訳）で、足すと二重に数える'
    en: Granularity of area_code. national=whole country (1), prefecture=prefecture
      (47), city=city and the special ward area (793), ward=ward of a designated city
      and special ward (198), town_village=town and village (926). Only prefecture,
      or only the combination of city and town_village, covers all of Japan exactly
      once; in either case the total of the population aged 15 and over matches the
      national 108,258,569. ward is a breakdown of city (e.g. Chiyoda Ward is a breakdown
      of the special ward area), and adding it counts twice
- name: parent_area
  title:
    ja: 上位地域の標準地域コード
    en: Standard area code of the parent area
  description:
    ja: 1つ上の階層の area_code。都道府県の親は全国、市・町村の親は都道府県、政令指定都市の区の親はその市、特別区の親は特別区部（13100）。全国は
      NULL
    en: area_code of the level one up. The parent of a prefecture is nationwide, of
      a city, town or village the prefecture, of a designated city's ward that city,
      of a special ward the ward area (13100). NULL for nationwide
- name: sex_code
  title:
    ja: 男女コード
    en: Sex code
  description:
    ja: 男女のコード。0=総数、1=男、2=女。同じ地域・同じ労働力状態で 男 + 女 = 総数 が全行で成り立つため、絞らずに合計すると2倍になる
    en: Sex code. 0=total, 1=male, 2=female. male + female = total holds in all rows
      for the same area and labor force status, so summing without filtering doubles
      the value
- name: sex
  title:
    ja: 男女
    en: Sex
  description:
    ja: sex_code に対応する区分名（総数／男／女）
    en: Category name corresponding to sex_code (total / male / female)
- name: labor_status_code
  title:
    ja: 労働力状態コード
    en: Labor force status code
  description:
    ja: 労働力状態のコード。0=総数、1=労働力人口、11=就業者、111/112/113/114=就業者の内訳（主に仕事／家事のほか仕事／通学のかたわら仕事／休業者）、12=完全失業者、2=非労働力人口、21/22/23=非労働力人口の内訳（家事／通学／その他）、3=労働力状態「不詳」。総数と大区分と内訳が同じ列に混在する
    en: Labour force status code. 0=total, 1=labor force, 11=employed persons, 111/112/113/114=breakdown
      of employed persons (mainly working / working besides housework / working besides
      attending school / temporarily absent from work), 12=totally unemployed persons,
      2=not in the labor force, 21/22/23=breakdown of persons not in the labor force
      (housework / attending school / other), 3=labor force status "不詳" (unknown).
      Totals, major categories and breakdowns are mixed in the same column
- name: labor_status
  title:
    ja: 労働力状態
    en: Labor force status
  description:
    ja: labor_status_code に対応する区分名。内訳の名称は原典どおり括弧付き（「（就業者）休業者」など）
    en: 'Category name corresponding to labor_status_code. Breakdown names are parenthesized
      as in the source ("（就業者）休業者" (employed: persons temporarily not at work), etc.)'
- name: labor_status_level
  title:
    ja: 労働力状態の階層
    en: Labor force status level
  description:
    ja: 労働力状態の階層の深さ。1=総数と大区分（労働力人口・非労働力人口・労働力状態「不詳」）、2=その内訳（就業者・完全失業者・家事・通学・その他）、3=就業者の内訳。合計に使えるのは
      labor_status_level = 1 かつ labor_status_code <> '0' の3行で、その和が総数に一致する
    en: Depth of the labour force status hierarchy. 1=total and major categories (labor
      force, not in the labor force, labor force status "不詳" (unknown)), 2=their breakdown
      (employed persons, totally unemployed persons, housework, attending school,
      other), 3=breakdown of employed persons. Only the 3 rows with labor_status_level
      = 1 and labor_status_code <> '0' can be used for totals, and their sum matches
      the total
- name: unit
  title:
    ja: 単位
    en: Unit
  description:
    ja: 単位。この表では常に「人」
    en: Unit. Always "人" (persons) in this table
- name: value
  title:
    ja: 人口
    en: Population
  description:
    ja: 15歳以上人口（人）。2020年10月1日現在。原典が「-」の区分は NULL。内訳の合計が総数と一致することから、「-」は該当者がいない（0人）ことを表す。全町避難が続いた双葉町だけは39行すべてが「-」で、全項目が
      NULL になる
    en: Population aged 15 and over (persons). As of October 1, 2020. Categories shown
      as "-" in the original are NULL. Since the sum of the breakdown matches the
      total, "-" means there is no applicable person (0 persons). Only Futaba town,
      where the whole-town evacuation continued, has "-" in all 39 rows, and all items
      are NULL
---
# 令和2年国勢調査 就業状態等基本集計（census スキーマ）

市区町村・都道府県の単位で、働いているかどうか（労働力状態）と、働き方（従業上の地位）を持つ2つのテーブルです。[市区町村別 基本集計](census_population_and_households_by_city_2020.fdl.md)が人口と世帯を扱うのに対し、こちらは就業の側面を扱います。働く場所・通う場所の側から見るときは[昼夜間人口と通勤・通学流動](census_commuting_flows_by_city.fdl.md)を使います。地域を並べて労働力率や非正規雇用の割合を比べたいときに使います。

| テーブル | 内容 | 区分の列 | 値 |
|---------|------|---------|----|
| population_by_labor_status_and_city | 男女・労働力状態別 15歳以上人口 | labor_status_code / labor_status | 人口 |
| employed_persons_by_employment_status_and_city | 男女・従業上の地位別 就業者数 | employment_status_code / employment_status | 就業者数 |

どちらも縦持ちで、1地域あたり `population_by_labor_status_and_city` が 39行（男女3 × 労働力状態13）、`employed_persons_by_employment_status_and_city` が 36行（男女3 × 従業上の地位12）です。年齢は総数のみで、年齢階級別の内訳は含みません。

出典: [令和2年国勢調査 就業状態等基本集計](https://www.e-stat.go.jp/statistics/00200521)（第1-2-1表・第3-2表）

## 粒度を混ぜると二重に数える

`area_code` は [市区町村別 基本集計](census_population_and_households_by_city_2020.fdl.md) と同じ標準地域コード（5桁）で、そこから2000年（平成12年）市区町村の再掲を除いた1,965地域です。粒度は `area_level` で判別します。

| area_level | 内容 | 地域数 | 15歳以上人口の合計 |
|-----------|------|-------:|------------------:|
| national | 全国 | 1 | 108,258,569 |
| prefecture | 都道府県 | 47 | 108,258,569 |
| city | 市・特別区部 | 793 | 99,161,646 |
| town_village | 町村 | 926 | 9,096,923 |
| ward | 政令指定都市の区・特別区 | 198 | 31,968,922 |

日本全域をちょうど1回覆うのは `prefecture` だけ、または `city` と `town_village` の組だけです。東京23区が `city` ではなく `ward` に入る点も基本集計と同じで、`city` に入るのは23区をまとめた「特別区部」（`13100`）1行です。

## 総数・大区分・内訳が同じ列に並ぶ

区分の列には総数もその内訳も縦に並びます。深さは `labor_status_level` / `employment_status_level` に出ています。

| labor_status_code | labor_status | level |
|------------------|-------------|------:|
| 0 | 総数 | 1 |
| 1 | 労働力人口 | 1 |
| 11 | 就業者 | 2 |
| 111 / 112 / 113 / 114 | 主に仕事 / 家事のほか仕事 / 通学のかたわら仕事 / 休業者 | 3 |
| 12 | 完全失業者 | 2 |
| 2 | 非労働力人口 | 1 |
| 21 / 22 / 23 | 家事 / 通学 / その他 | 2 |
| 3 | 労働力状態「不詳」 | 1 |

合計に使えるのは `labor_status_level = 1` かつ `labor_status_code <> '0'` の3行（労働力人口・非労働力人口・労働力状態「不詳」）で、その和が総数に一致します。男女（`sex_code`）も総数・男・女が同じ列に並ぶので、併せて絞ります。

```sql
-- 市区町村別の労働力率（労働力人口 ÷ 15歳以上人口）
SELECT
    area_name,
    MAX(value) FILTER (WHERE labor_status_code = '1')
        / MAX(value) FILTER (WHERE labor_status_code = '0') AS labor_force_rate
FROM e_stat.census.population_by_labor_status_and_city
WHERE sex_code = '0' AND area_level IN ('city', 'town_village')
GROUP BY area_code, area_name
ORDER BY labor_force_rate DESC
LIMIT 10
```

## 従業上の地位には再掲がある

`employed_persons_by_employment_status_and_city` の区分は総数・大区分（雇用者・役員・業主・家族従業者・家庭内職者・不詳）と、雇用者の内訳（正規の職員・従業員／派遣社員／パート・アルバイト・その他）です。

これに加えて「（再掲）雇用者（役員を含む）」（`R1`）があります。level は大区分と同じ 1 ですが、雇用者と役員を足し直した再掲なので、一緒に合計すると二重に数えます。`is_reprint` で分けてあるので、合計するときは `employment_status_level = 1 AND employment_status_code <> '0' AND NOT is_reprint` の7行を使います。

```sql
-- 市区町村別の非正規雇用の割合（派遣社員 + パート・アルバイト ÷ 雇用者）
SELECT
    area_code,
    area_name,
    SUM(value) FILTER (WHERE employment_status_code IN ('12', '13'))
        / SUM(value) FILTER (WHERE employment_status_code = '1') AS nonregular_share
FROM e_stat.census.employed_persons_by_employment_status_and_city
WHERE sex_code = '0' AND area_level IN ('city', 'town_village')
GROUP BY area_code, area_name
ORDER BY nonregular_share DESC
LIMIT 10
```

同じ地域名の市町村が複数の県にあります（川上村は長野県と奈良県、東村は沖縄県）。並べるときは `area_code` も一緒に出してください。

## 2つのテーブルをつなぐ

`employed_persons_by_employment_status_and_city` の総数（`employment_status_code = '0'`）は、`population_by_labor_status_and_city` の就業者（`labor_status_code = '11'`）と全行で一致します。働き方の内訳を労働力状態の側から見るときは、この2つで結合します。

```sql
-- 男女別の正規雇用比率（都道府県）
SELECT
    e.area_name,
    e.sex,
    SUM(e.value) FILTER (WHERE e.employment_status_code = '11')
        / SUM(e.value) FILTER (WHERE e.employment_status_code = '0') AS regular_share
FROM e_stat.census.employed_persons_by_employment_status_and_city e
WHERE e.area_level = 'prefecture' AND e.sex_code IN ('1', '2')
GROUP BY e.area_name, e.sex
ORDER BY e.area_name, e.sex
```

## 収録の範囲と欠測

年齢は総数のみです。年齢階級別（5歳階級）の労働力状態は原典にはありますが、このテーブルには含みません。

`population_by_labor_status_and_city` の総数（`labor_status_code = '0'`）は年齢が判明した15歳以上人口で、全国で 108,258,569 です。`population_and_households_by_city_2020` の `population`（全国 126,146,099）との差 17,887,530 には15歳未満と年齢「不詳」が含まれます。就業に関する比率の分母には、`population` ではなくこのテーブルの総数を使ってください。

原典が「-」の区分は NULL です。内訳の合計が総数と一致することから、「-」は該当者がいない（0人）ことを表します。全町避難が続いた双葉町だけは全行が「-」で、全項目が NULL になります。

## 他のテーブルとつなぐ

`area_code` は標準地域コード（5桁）です。`population_and_households_by_city_2020` の `area_code`、`soumu.code.municipalities` の `area_code`、`census_small_area_*` の市区町村行、`boundary.small_area_boundaries` の `key_code` の上位5桁と同じ体系です。

```sql
-- 人口10万人以上の市区町村で、完全失業率の高い順
SELECT
    m.area_name,
    m.population,
    l.unemployment_rate
FROM e_stat.census.population_and_households_by_city_2020 m
JOIN (
    SELECT
        area_code,
        MAX(value) FILTER (WHERE labor_status_code = '12')
            / MAX(value) FILTER (WHERE labor_status_code = '1') AS unemployment_rate
    FROM e_stat.census.population_by_labor_status_and_city
    WHERE sex_code = '0'
    GROUP BY area_code
) l USING (area_code)
WHERE m.area_level IN ('city', 'town_village') AND m.population >= 100000
ORDER BY l.unemployment_rate DESC
LIMIT 10
```

産業別の就業者数は市区町村の粒度でも[小地域集計](../../../docs/census/index.md)の `employed_persons_by_industry_and_small_area` にあります（`area_level = 'municipality'`）。ただしそちらは政令指定都市を区の単位で持つので、市全体の行はありません。

`lg_code` や `address_br` が使う全国地方公共団体コードは6桁で、末尾にチェックデジットが付く別の体系です。結合するときは桁と体系を揃えてください。

## 補足: 国勢調査 市区町村別 就業状態等基本集計（census スキーマ）

令和2年国勢調査 就業状態等基本集計から、市区町村・都道府県の粒度で労働力状態と
従業上の地位を取った2表です。どちらも縦持ちで、年齢は総数のみです。

従業上の地位には「（再掲）雇用者（役員を含む）」があり、level は大区分と同じ 1 です。
合計するときは is_reprint = false も併せて絞ります。

## 補足: census.employed_persons_by_employment_status_and_city

令和2年国勢調査 就業状態等基本集計から、全国・都道府県・市区町村ごとの15歳以上就業者を男女別・従業上の地位別（雇用者／正規の職員・従業員／派遣社員／パート・アルバイト／役員／業主／家族従業者 など）に集計した表。
1地域につき 男女3区分 × 従業上の地位12区分 = 36行の縦持ちで、地域は1,965。
さらに「（再掲）雇用者（役員を含む）」は level=1 だが雇用者と役員の再掲なので、is_reprint = true で分けてある。

## 補足: census.population_by_labor_status_and_city

令和2年国勢調査 就業状態等基本集計から、全国・都道府県・市区町村ごとの15歳以上人口を男女別・労働力状態別（労働力人口／就業者／完全失業者／非労働力人口）に集計した表。
1地域につき 男女3区分 × 労働力状態13区分 = 39行の縦持ちで、地域は1,965。
1 は総数と大区分（労働力人口・非労働力人口・労働力状態「不詳」）、2 はその内訳（就業者・完全失業者・家事・通学・その他）、3 は就業者の内訳。

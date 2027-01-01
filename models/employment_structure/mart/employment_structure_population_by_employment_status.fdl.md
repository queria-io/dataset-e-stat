---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: employment_structure.population_by_employment_status
title:
  ja: 就業状態・雇用形態別15歳以上人口
  en: Population aged 15 and over by employment status and type of employment
description:
  ja: '就業構造基本調査の15歳以上人口を、就業状態・雇用形態・地域・男女・年齢階級などで持つテーブルです。2017年と2022年の2回分です。


    - 就業状態は「うち」の行が縦に積まれているので、合計しないでください

    - 地域は全国・都道府県と主な市だけです

    - 標本調査の推定値で、百人単位に丸めてあります'
  en: 'The population aged 15 and over from the Employment Status Survey, by employment
    status, type of employment, area, sex, and age group. It covers 2 surveys, 2017
    and 2022.


    - Rows for "of which" employment statuses are stacked, so do not add them up.

    - Areas are only the nation, prefectures, and major cities.

    - Values are estimates from a sample survey and are rounded to hundreds.'
topics:
- e-stat
- 就業構造基本調査
- 就業
- 有業率
- 非正規雇用
- 雇用形態
- 労働
primary_key:
- year
- area_code
- sex_code
- marital_status_code
- education_code
- status_code
- age_class_code
sources:
- id: dbview-0003222786
  url: https://www.e-stat.go.jp/dbview?sid=0003222786
- id: dbview-0004008431
  url: https://www.e-stat.go.jp/dbview?sid=0004008431
columns:
- name: year
  title:
    ja: 調査年
    en: Survey year
  description:
    ja: 調査年（西暦4桁）。2017 と 2022。調査は10月1日現在で5年ごと
    en: Survey year (4-digit Western year). 2017 and 2022. The survey is as of October
      1, every 5 years
- name: area_code
  title:
    ja: 地域コード
    en: Area code
  description:
    ja: 地域コード（5桁）。00000=全国、XX000=都道府県、XX001=都道府県市部（2017年のみ。00001 は全国市部）、それ以外は市。市のコードは統計に用いる標準地域コードで、東京は
      13100 特別区部の1行
    en: Area code (5 digits). 00000=nationwide, XX000=prefecture, XX001=urban part
      of the prefecture (2017 only; 00001 is all cities nationwide), others are cities.
      City codes are the standard area codes used in statistics, and Tokyo is a single
      row, 13100 special ward area
  entity: jp.city
- name: area_name
  title:
    ja: 地域名
    en: Area name
  description:
    ja: area_code に対応する地域名（全国、北海道、北海道市部、札幌市 など）
    en: Area name corresponding to area_code ("全国" (nationwide), "北海道" (Hokkaido),
      "北海道市部" (urban areas of Hokkaido), "札幌市" (Sapporo City), etc.)
- name: area_kind
  title:
    ja: 地域の段
    en: Area tier
  description:
    ja: 地域の段。national / prefecture / urban_part（都道府県市部・全国市部。2017年のみ）/ city（市）。都道府県の行は市部と市を含むので、段をまたいで足すと二重に数える。市が載る範囲は年で違い、2017年は政令指定都市と東京特別区部の21市、2022年は県庁所在都市と人口30万以上の市を加えた86市
    en: 'Area level. national / prefecture / urban_part (urban part of a prefecture
      or all cities nationwide; 2017 only) / city. Prefecture rows include the urban
      part and cities, so adding across levels double-counts. The range of cities
      listed differs by year: 21 cities in 2017 (designated cities and the Tokyo special
      ward area), and 86 cities in 2022, adding prefectural capitals and cities with
      a population of 300,000 or more'
- name: prefecture_code
  title:
    ja: 都道府県コード
    en: Prefecture code
  description:
    ja: area_code の先頭2桁。全国と全国市部は NULL
    en: First 2 digits of area_code. NULL for nationwide and all cities nationwide
  entity: jp.prefecture
- name: sex_code
  title:
    ja: 男女コード
    en: Sex code
  description:
    ja: 男女コード。0=総数、1=男、2=女。総数と内訳が同じ列にあるので、絞らずに集計すると二重に数える
    en: Sex code. 0=total, 1=male, 2=female. Totals and breakdowns are in the same
      column, so aggregating without filtering double counts
- name: sex
  title:
    ja: 男女
    en: Sex
  description:
    ja: sex_code に対応する名称
    en: Name corresponding to sex_code
- name: marital_status_code
  title:
    ja: 配偶関係コード
    en: Marital status code
  description:
    ja: 配偶関係コード。0=総数、1=うち未婚。未婚以外の区分はこの表に無い
    en: Marital status code. 0=total, 1=of which never married. Categories other than
      never married are not in this table
- name: marital_status
  title:
    ja: 配偶関係
    en: Marital status
  description:
    ja: marital_status_code に対応する名称
    en: Name corresponding to marital_status_code
- name: education_code
  title:
    ja: 教育コード
    en: Education code
  description:
    ja: 教育コード。0=総数、1=卒業者、2=在学者（2022年のみ）。卒業者と在学者の合計は総数にならない（どちらにも当たらない人が総数に含まれ、差は2022年の全国で最大171万人）
    en: Education code. 0=total, 1=graduates, 2=students (2022 only). Graduates plus
      students does not equal the total (people who are neither are included in the
      total; the difference is up to 1.71 million nationwide in 2022)
- name: education
  title:
    ja: 教育
    en: Education
  description:
    ja: education_code に対応する名称。卒業者は2017年が「うち卒業者」、2022年が「卒業者」で、コードは同じ 1
    en: Name corresponding to education_code. Graduates are labeled "うち卒業者" (of which
      graduates) in 2017 and "卒業者" (graduates) in 2022, with the same code 1
- name: status_code
  title:
    ja: 就業状態等コード
    en: Labor force status, etc. code
  description:
    ja: 就業状態・従業上の地位・雇用形態のコード。0=総数（15歳以上人口）、1=うち有業者、11=うち雇用者、111=うち正規の職員・従業員、112=うち非正規の職員・従業員、1121=うちパート・アルバイト
    en: Code for employment status, status in employment, and employment type. 0=total
      (population aged 15 and over), 1=of which persons engaged in work, 11=of which
      employees, 111=of which regular staff, 112=of which non-regular staff, 1121=of
      which part-time and arubaito (side job) workers
- name: status
  title:
    ja: 就業状態等
    en: Labor force status, etc.
  description:
    ja: status_code に対応する名称
    en: Name corresponding to status_code
- name: status_level
  title:
    ja: 就業状態等の階層
    en: Labor force status, etc. hierarchy
  description:
    ja: 就業状態等の階層の深さ（1〜4）。level=1 に総数と有業者が同居しているので、level で絞っても内訳にはならない
    en: Depth of the employment status hierarchy (1~4). level=1 mixes the total and
      persons engaged in work, so filtering by level does not give a breakdown
- name: status_parent
  title:
    ja: 上位の就業状態等コード
    en: Parent employment status code
  description:
    ja: 1つ上の階層の status_code。総数と有業者は NULL
    en: status_code of the level one up. NULL for total and employed persons
- name: age_class_code
  title:
    ja: 年齢階級コード
    en: Age group code
  description:
    ja: 年齢階級コード。0=総数、1=15〜34歳、2=35〜54歳、3=55〜74歳、4=75歳以上
    en: Age group code. 0=total, 1=ages 15~34, 2=ages 35~54, 3=ages 55~74, 4=75 and
      over
- name: age_class
  title:
    ja: 年齢階級
    en: Age group
  description:
    ja: age_class_code に対応する名称
    en: Name corresponding to age_class_code
- name: unit
  title:
    ja: 単位
    en: Unit
  description:
    ja: 単位。人
    en: Unit. "人" (persons)
- name: value
  title:
    ja: 人数
    en: Number of persons
  description:
    ja: 人数（人）。百人単位に丸めた推定値。原典で「-」（該当数値なし）のセルは NULL で、市・在学者・細かい区分に多い
    en: Number of persons (persons). Estimate rounded to the nearest hundred. Cells
      shown as "-" (no applicable figure) in the source are NULL, common for cities,
      persons attending school and detailed categories
---
# 就業構造基本調査（population_by_employment_status）

就業状態・従業上の地位・雇用形態別の15歳以上人口を、地域・男女・配偶関係・教育・年齢階級ごとに収録します。テーブルは `e_stat.employment_structure.population_by_employment_status`。調査は5年ごとで、2017年と2022年の2回分、114,480行です。有業率（有業者 ÷ 15歳以上人口）と非正規の割合（非正規 ÷ (正規 + 非正規)）を都道府県や大きな市で比べられます。

出典: [総務省統計局 就業構造基本調査](https://www.e-stat.go.jp/statistics/00200532)

## 都道府県で並べる

```sql
SELECT area_name,
    round(100.0 * MAX(value) FILTER (WHERE status_code = '112')
        / (MAX(value) FILTER (WHERE status_code = '111') + MAX(value) FILTER (WHERE status_code = '112')), 1) AS non_regular_pct
FROM e_stat.employment_structure.population_by_employment_status
WHERE year = 2022 AND area_kind = 'prefecture'
  AND sex_code = '0' AND marital_status_code = '0' AND education_code = '0' AND age_class_code = '0'
GROUP BY area_name
ORDER BY non_regular_pct DESC
```

2022年の非正規の割合は京都府が40.7%で最も高く、奈良県40.6%、滋賀県40.2%と続きます。最も低いのは富山県の32.3%です。全国は36.9%で、2017年の38.2%から下がりました。

## 5年の変化を見る

```sql
SELECT area_name, year,
    round(100.0 * MAX(value) FILTER (WHERE status_code = '1') / MAX(value) FILTER (WHERE status_code = '0'), 1) AS employment_rate
FROM e_stat.employment_structure.population_by_employment_status
WHERE area_kind IN ('national', 'prefecture')
  AND sex_code = '2' AND marital_status_code = '0' AND education_code = '0' AND age_class_code = '2'
GROUP BY area_name, year
ORDER BY area_name, year
```

35〜54歳の女性の有業率は、全国で2017年の76.2%から2022年の79.8%に上がりました。

## 就業状態は「うち」の入れ子

`status_code` は内訳ではなく「うち」の行です。`0` 総数 ⊃ `1` うち有業者 ⊃ `11` うち雇用者 ⊃ `111` うち正規 / `112` うち非正規 ⊃ `1121` うちパート・アルバイト。足し上げると何重にも数えます。雇用者には会社などの役員を含むので、正規と非正規の合計は雇用者より少なくなります。

## 地域の並びは年で違う

2017年は全国・都道府県とその市部・政令指定都市と東京特別区部の21市、2022年は全国・都道府県と、政令指定都市・県庁所在都市・人口30万以上の86市です。市区町村すべては無く、市を年をまたいで比べられるのは2017年にも載る21市だけです。都道府県の行は市部と市を含むので、`area_kind` をそろえて比べます。

## 標本調査の推定値

値は百人単位に丸めた推定値で、男女や年齢階級を足すと総数と最大100〜200人ずれます。原典で「-」（該当数値なし）のセルは NULL です。市や細かい区分ほど標本が小さく、値が NULL になるセルも多くなります。

## 補足: 就業構造基本調査 就業状態・雇用形態別の15歳以上人口（employment_structure スキーマ）

就業構造基本調査の第7-1表です。調査は5年ごと（10月1日現在）で、2017年と2022年の2回を
1つの表に積んであります。有業者・雇用者・正規の職員・従業員・非正規の職員・従業員・
パート・アルバイトの人数が、地域・男女・配偶関係（総数／うち未婚）・教育（総数／卒業者／在学者）・
年齢階級（4区分）ごとに引けます。114,480行です。

労働力調査（`labor` スキーマ）は地域ブロックまでしか無いので、都道府県や大きな市で
有業率や非正規の割合を比べるときはこちらを使います。

2022年は京都府が40.7%で最も高く、奈良県40.6%、滋賀県40.2%と続きます。最も低いのは
富山県の32.3%です。全国は36.9%（2017年は38.2%）、有業率は60.9%（2017年は59.7%）で、
統計局の公表値と一致します。

#### 就業状態は「うち」の入れ子

- `0` 総数（15歳以上人口）⊃ `1` うち有業者 ⊃ `11` うち雇用者
- `11` うち雇用者 ⊃ `111` うち正規の職員・従業員 と `112` うち非正規の職員・従業員
- `112` ⊃ `1121` うちパート・アルバイト

足し上げると何重にも数えます。雇用者には会社などの役員を含むので、正規と非正規の合計は
雇用者より少なく、差が役員にあたります。無業者の行はありません（総数 − 有業者で出ます）。

#### 地域の並びは年で違う

| area_kind | 2017年 | 2022年 |
|-----------|--------|--------|
| national | 全国 | 全国 |
| prefecture | 47都道府県 | 47都道府県 |
| urban_part | 全国市部と47都道府県市部 | なし |
| city | 政令指定都市と東京特別区部の21市 | 政令指定都市・県庁所在都市・人口30万以上の市の86市 |

市区町村すべては無く、市の比較を年をまたいでできるのは2017年にも載る21市だけです。
都道府県の行は市部と市を含むので、段をまたいで足すと二重に数えます。

#### 標本調査の推定値

値は百人単位に丸めた推定値です。男女の合計と総数は最大100人、年齢階級の合計と総数は
最大200人ずれます。原典で「-」（該当数値なし）のセルは NULL で、全体の13.8%です。
市・在学者・細かい区分ほど多くなります。教育の卒業者と在学者の合計は総数になりません
（どちらにも当たらない人が総数に含まれます）。

## 補足: employment_structure.population_by_employment_status

調査は5年ごとで、年次の系列ではない。
2022年の全国の非正規の割合は 21,110,300 ÷ (36,114,600 + 21,110,300) = 36.9%。
area_kind で段を分けて比べる。
就業状態（status）は「総数 ⊃ うち有業者 ⊃ うち雇用者 ⊃ うち正規／うち非正規 ⊃ うちパート・アルバイト」の入れ子で、内訳ではなく「うち」の行が縦に積まれている。
標本調査による推定値で、値は百人単位に丸められている。
2017年 https://www.e-stat.go.jp/dbview?sid=00032227862022年 https://www.e-stat.go.jp/dbview?sid=0004008431統計局ポータル: https://www.e-stat.go.jp/statistics/00200532

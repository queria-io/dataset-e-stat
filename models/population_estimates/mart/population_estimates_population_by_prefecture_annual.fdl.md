---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: population_estimates.population_by_prefecture_annual
title:
  ja: 都道府県別 男女別の総人口・日本人人口（人口推計、令和2年国勢調査基準）
  en: Total and Japanese population by sex and prefecture (Population Estimates, 2020
    Census base)
description:
  ja: '人口推計の各年10月1日現在人口を、全国と都道府県別に、男女別・総人口と日本人人口で持つテーブルです。2005年・2010年・2015年・2020年（国勢調査の人口）と2021〜2024年（推計）の8時点を収録しています。


    - 令和2年国勢調査を基準にした値です。令和7年国勢調査を基準にした値は含みません

    - 男女と人口の種類は計と内訳が同じ列に並ぶので、絞ってから合計してください'
  en: 'The population as of October 1 of each year in the Population Estimates, for
    the nation and prefectures, by sex, and as total population and Japanese population.
    It has 8 points in time: 2005, 2010, 2015, and 2020 (Population Census figures)
    and 2021 to 2024 (estimates).


    - The values are based on the 2020 Population Census. Values based on the 2025
    Population Census are not included.

    - Sex and population type have totals and breakdowns in the same column, so filter
    before you sum.'
topics:
- e-stat
- 人口推計
- 推計人口
- 総人口
- 日本人人口
- 都道府県
- 男女別
primary_key:
- area_code
- sex_code
- population_type_code
- time
sources:
- id: dbview-0003448232
  url: https://www.e-stat.go.jp/dbview?sid=0003448232
columns:
- name: area_code
  title:
    ja: 地域コード（5桁）
    en: Area code (5 digits)
  description:
    ja: 標準地域コード。全国は 00000、都道府県は 13000 のように末尾 000
    en: Standard area code. 00000 for the whole country; prefectures end in 000, like
      13000
  entity: jp.city
- name: area_name
  title:
    ja: 地域名
    en: Area name
- name: area_level
  title:
    ja: 地域の粒度
    en: Area granularity
  description:
    ja: national=全国、prefecture=都道府県
    en: national=whole country, prefecture=prefecture
- name: sex_code
  title:
    ja: 男女コード
    en: Sex code
  description:
    ja: 000=男女計、001=男、002=女
    en: 000=both sexes, 001=male, 002=female
- name: sex
  title:
    ja: 男女
    en: Sex
- name: population_type_code
  title:
    ja: 人口の種類コード
    en: Population type code
  description:
    ja: 001=総人口、002=日本人人口
    en: 001=total population, 002=Japanese population
- name: population_type
  title:
    ja: 人口の種類
    en: Population type
- name: time
  title:
    ja: 時間軸コード
    en: Time axis code
  description:
    ja: e-Stat の時間軸コード。2015年は 2015000001 のように、2005〜2015年は末尾が 01、2020年以降は 2020000000
      のように末尾が 00
    en: 'e-Stat time axis code. 2015 is like 2015000001: 2005-2015 end in 01, and
      2020 onward end in 00, like 2020000000'
- name: year
  title:
    ja: 年
    en: Year
  description:
    ja: time から切り出した西暦4桁。10月1日現在
    en: 4-digit Western year extracted from time. As of October 1
- name: population
  title:
    ja: 人口
    en: Population
  description:
    ja: 人口（千人）。千人未満を丸めた値で、男と女を足すと男女計と最大1千人、都道府県を足すと全国と最大3千人ずれる
    en: Population (thousand persons). Values rounded to the nearest thousand, so
      male plus female differs from the total of both sexes by up to 1 thousand persons,
      and the sum of prefectures differs from the nationwide figure by up to 3 thousand
      persons
metrics:
- name: population
  agg: sum
  expr: population
annotations:
  queria:
    metrics:
      population:
        title:
          ja: 人口
          en: Population
        aliases:
        - 総人口
        - 人口推計
        - 都道府県の人口
        unit:
          ja: 人
          en: persons
        scale: 1000
        time:
          column: year
        by:
        - column: area_code
          label: area_name
        - column: sex_code
          label: sex
        - column: population_type_code
          label: population_type
        default:
          area_code: '00000'
          sex_code: '000'
          population_type_code: '001'
        chart:
        - trend
        - rank
        - map
        caveats:
          ja: 各年10月1日現在の総人口（男女計）です。千人単位に丸めた値です。
          en: Total population (both sexes) as of October 1 each year, rounded to
            the nearest thousand.
---
# 人口推計 都道府県別の男女別人口

| テーブル | 内容 | 主なカラム |
|---------|------|-----------|
| population_by_prefecture_annual | 全国と47都道府県の男女別の総人口・日本人人口（千人）。2005・2010・2015・2020・2021〜2024年の10月1日現在 | area_code / area_name / area_level / sex_code / sex / population_type_code / population_type / time / year / population |

総務省統計局の人口推計（各年10月1日現在人口、令和2年国勢調査基準）の統計表 0003448232 です。
国勢調査のない年の人口を、都道府県別に年ごとに見られます。

```sql
-- 2020年から2024年の都道府県別の総人口の増減率
SELECT area_name,
    max(population) FILTER (WHERE year = 2024) AS population_2024,
    round(100.0 * (max(population) FILTER (WHERE year = 2024)
        - max(population) FILTER (WHERE year = 2020))
        / max(population) FILTER (WHERE year = 2020), 2) AS change_pct
FROM e_stat.population_estimates.population_by_prefecture_annual
WHERE area_level = 'prefecture' AND sex_code = '000' AND population_type_code = '001'
GROUP BY area_name
ORDER BY change_pct
LIMIT 5;
```

## 計と内訳が同じ列に並ぶ

男女は男女計（000）と男（001）・女（002）、人口の種類は総人口（001）と日本人人口（002）が同じ列にあります。
使わない軸は男女計・総人口に固定します。固定しないと、計と内訳を足して二重に数えます。
全国（area_level = 'national'）の行も都道府県と同じ列にあるので、都道府県を足すときは area_level で絞ります。

## 2020年までは国勢調査、2021年からは推計

2005年・2010年・2015年・2020年は国勢調査の人口（2020年は基準にした令和2年国勢調査）で、2021年以降は人口推計の値です。

## 基準が変わると過去の値が置き換わる

人口推計は5年に1度、国勢調査の結果で過去の推計値を改定します。このテーブルは令和2年国勢調査基準の値で、
令和7年国勢調査基準の表が公開されても、このテーブルには入りません。

## 千人未満の丸め

値は千人単位に丸めてあります。男と女の和は男女計と最大1千人、都道府県の和は全国と最大3千人（実測）ずれます。

出典: 総務省統計局 人口推計。
https://www.e-stat.go.jp/statistics/00200524

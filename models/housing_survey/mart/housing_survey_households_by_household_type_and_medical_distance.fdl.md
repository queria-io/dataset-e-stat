---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: housing_survey.households_by_household_type_and_medical_distance
title:
  ja: 世帯の型・最寄りの医療機関までの距離別主世帯数（令和5年住宅・土地統計調査）
  en: Principal households by type of household and distance to the nearest medical
    institution (2023 Housing and Land Survey)
description:
  ja: '令和5年住宅・土地統計調査の主世帯数を、全国・都道府県・21大都市別に、世帯の型（34区分）と最寄りの医療機関までの距離（4区分）で分けたテーブルです。


    - 距離は、調査区の中心から最寄りの医療機関までの道路に沿った最短の距離です

    - 標本調査の推定値です

    - 地域は全国・都道府県・21大都市（政令指定都市と東京都特別区部）だけです'
  en: 'The number of principal households in the 2023 Housing and Land Survey for
    the nation, prefectures, and 21 major cities, divided by type of household (34
    groups) and distance to the nearest medical institution (4 groups).


    - The distance is the shortest distance along roads from the center of the enumeration
    district to the nearest medical institution

    - Values are estimates from a sample survey

    - Areas are the nation, prefectures, and 21 major cities (designated cities and
    the special wards area of Tokyo) only'
topics:
- e-stat
- 住宅・土地統計調査
- 医療機関
- 住環境
- 高齢者
- 都道府県
temporal_coverage:
  start: '2023'
  end: '2023'
primary_key:
- area_code
- household_type_code
- distance_code
sources:
- e-stat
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
  description: national=全国、prefecture=都道府県、municipality=政令指定都市と東京都特別区部（13100）
- name: parent_area
  title:
    ja: 1つ上の地域コード
    en: Parent area code
- name: household_type_code
  title: 世帯の型コード
  description: 0 総数、1〜6 世帯人員（6 は 6 人以上）、11 65歳未満の単身、12 65歳以上の単身、121 うち75歳以上の単身、21
    夫婦のみ、211 高齢夫婦 など。総数・世帯人員・内訳が同じ列に並ぶ
- name: household_type
  title:
    ja: 世帯の型
    en: Household type
- name: distance_code
  title: 最寄りの医療機関までの距離コード
  description: 0 総数、1 250m未満、2 250〜500m未満、3 500〜1,000m未満、4 1,000m以上
- name: distance
  title: 最寄りの医療機関までの距離
- name: households
  title:
    ja: 主世帯数
    en: Number of principal households
  description: 主世帯数（世帯）。標本調査の推定値で、丸めてある。原典の「-」は NULL
metrics:
- name: households
  agg: sum
  expr: households
---
# 住宅・土地統計調査 最寄りの医療機関までの距離別主世帯数

| テーブル | 内容 | 主な列 |
|---------|------|-----------|
| households_by_household_type_and_medical_distance | 主世帯数を世帯の型（34区分）・最寄りの医療機関までの距離（4区分）で分けた表。全国・都道府県・21大都市。2023年 | area_code / area_name / area_level / parent_area / household_type_code / household_type / distance_code / distance / households |

令和5年住宅・土地統計調査の統計表 0004025594（第207-1表）です。地域は全国・都道府県・21大都市（政令指定都市と東京都特別区部）だけで、ほかの市区町村は載りません。標本調査の推定値です。

```sql
-- 最寄りの医療機関まで 500m 以上の主世帯の割合が高い都道府県
SELECT area_code, area_name,
    round(100.0 * sum(households) FILTER (WHERE distance_code IN ('3', '4'))
        / sum(households) FILTER (WHERE distance_code IN ('1', '2', '3', '4')), 1) AS beyond_500m_pct
FROM e_stat.housing_survey.households_by_household_type_and_medical_distance
WHERE household_type_code = '0' AND area_level = 'prefecture'
GROUP BY area_code, area_name
ORDER BY beyond_500m_pct DESC
LIMIT 10;
```

## 距離の測り方

距離は、調査区の中心から最寄りの医療機関までの、道路に沿った最短の距離です。住宅ごとの距離ではありません。

## 計と内訳が同じ列に並ぶ

世帯の型は、総数（0）、世帯人員（1〜6）、その内訳（11 65歳未満の単身、12 65歳以上の単身、211 高齢夫婦など）が同じ列にあります。距離も総数（0）と内訳（1〜4）が同じ列にあります。集計するときは使わない軸を総数（0）に固定します。固定しないと二重に数えます。

## 標本調査の誤差

住宅・土地統計調査は標本調査で、小さい地域や小さい区分ほど推定値の誤差が大きくなります。

出典: 総務省統計局 令和5年住宅・土地統計調査。
https://www.e-stat.go.jp/stat-search/database?statdisp_id=0004025594

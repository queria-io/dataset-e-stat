---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: housing_survey.households_by_income_class_and_tenure_and_city
title:
  ja: 市区町村別 世帯の年間収入階級・住宅の所有の関係別主世帯数（令和5年住宅・土地統計調査）
  en: Primary households by annual income class and tenure by municipality (2023 Housing
    and Land Survey)
description:
  ja: '令和5年住宅・土地統計調査の主世帯数を、全国・都道府県・市区町村別に、年間収入階級と住宅の所有の関係で分けたテーブルです。


    - 標本調査の推定値です

    - 市区町村の行は一部の町村を含まないので、足しても都道府県の値になりません'
  en: 'The number of primary households in the 2023 Housing and Land Survey for the
    nation, prefectures, and municipalities, divided by annual household income class
    and tenure of dwelling.


    - Values are estimates from a sample survey.

    - The municipality rows do not include some towns and villages, so they do not
    add up to the prefecture value.'
topics:
- e-stat
- 住宅・土地統計調査
- 年収
- 世帯の年間収入
- 持ち家
- 借家
- 市区町村
temporal_coverage:
  start: '2023'
  end: '2023'
primary_key:
- area_code
- tenure_code
- income_class_code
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
  description:
    ja: national=全国、prefecture=都道府県、municipality=市町村（政令指定都市は市全体、東京の23区は特別区部 13100
      の1行）、ward=政令指定都市の区と東京の特別区（13101〜13123）
    en: national=whole country, prefecture=prefecture, municipality=cities, towns
      and villages (a designated city is the whole city; the 23 wards of Tokyo are
      one row for the special ward area, 13100), ward=wards of designated cities and
      Tokyo special wards (13101-13123)
- name: parent_area
  title:
    ja: 1つ上の地域コード
    en: Parent area code
- name: tenure_code
  title:
    ja: 住宅の所有の関係コード
    en: Tenure of dwelling code
  description:
    ja: 0 総数、1 持ち家、2 借家、21 公営の借家、22 都市再生機構（UR）・公社の借家、23 民営借家、24 給与住宅。借家（2）は 21〜24
      の合計
    en: 0 total, 1 owned houses, 2 rented houses, 21 publicly owned rented houses,
      22 rented houses of the Urban Renaissance Agency (UR) and public corporations,
      23 privately owned rented houses, 24 issued houses. Rented houses (2) is the
      total of 21-24
- name: tenure
  title:
    ja: 住宅の所有の関係
    en: Tenure of dwelling
- name: income_class_code
  title:
    ja: 世帯の年間収入階級コード
    en: Annual household income class code
  description:
    ja: 00 総数、01 100万円未満 〜 11 1500万円以上の10区分（04 は欠番）。「不詳」は無いので、10区分の合計は総数より小さい
    en: 00 total, 01 under 1 million yen to 11 15 million yen or more in 10 classes
      (04 is a missing number). There is no 'unknown', so the sum of the 10 classes
      is smaller than the total
- name: income_class
  title:
    ja: 世帯の年間収入階級
    en: Annual household income class
- name: income_lower
  title:
    ja: 年収階級の下限（万円）
    en: Lower limit of annual income class (ten thousand yen)
  description:
    ja: この金額以上。総数の行は NULL
    en: This amount or more. NULL for total rows
- name: income_upper
  title:
    ja: 年収階級の上限（万円）
    en: Upper limit of annual income class (ten thousand yen)
  description:
    ja: この金額未満。1500万円以上と総数の行は NULL
    en: Less than this amount. NULL for the "1500万円以上" (15 million yen or more) and
      total rows
- name: households
  title:
    ja: 主世帯数
    en: Number of principal households
  description:
    ja: 主世帯数（世帯）。標本調査の推定値で、10世帯単位に丸めてある。原典の「-」は NULL
    en: Number of principal households (households). Estimate from a sample survey,
      rounded to units of 10 households. "-" in the original source is NULL
metrics:
- name: households
  agg: sum
  expr: households
---
# 住宅・土地統計調査 世帯の年間収入階級・住宅の所有の関係別主世帯数

| テーブル | 内容 | 主なカラム |
|---------|------|-----------|
| households_by_income_class_and_tenure_and_city | 主世帯数を年収階級（10区分）と住宅の所有の関係で分けた表。全国・都道府県・市区町村。2023年 | area_code / area_name / area_level / parent_area / tenure_code / tenure / income_class_code / income_class / income_lower / income_upper / households |

令和5年住宅・土地統計調査の統計表 0004021668 です。市区町村の行は全市・特別区・政令指定都市の区と、
人口1万5千人以上の町村などだけで、全町村は載りません。標本調査の推定値で、10世帯単位に丸めてあります。

```sql
-- 年収1000万円以上の主世帯の割合が高い市区町村
SELECT area_code, area_name,
    round(100.0 * sum(households) FILTER (WHERE income_lower >= 1000)
        / max(households) FILTER (WHERE income_class_code = '00'), 1) AS over_10m_pct
FROM e_stat.housing_survey.households_by_income_class_and_tenure_and_city
-- 東京の23区は ward なので、特別区部 (13100) の代わりに23区を並べる
WHERE tenure_code = '0'
    AND ((area_level = 'municipality' AND area_code <> '13100')
        OR (area_level = 'ward' AND area_code LIKE '131%'))
GROUP BY area_code, area_name
ORDER BY over_10m_pct DESC
LIMIT 10;
```

## 計と内訳が同じ列に並ぶ

所有の関係は総数（0）・持ち家（1）・借家（2）と借家の内訳（21〜24）が、年収階級は総数（00）と10区分が同じ列にあります。
年収階級に「不詳」の区分は無いので、10区分の合計は総数より小さくなります。割合は総数を分母にするか、10区分の合計を分母にするかを決めてから出します。

## 政令指定都市と東京23区は全体と区の両方がある

area_level = 'municipality' は政令指定都市を市全体で、東京の23区を特別区部（13100）の1行で持ちます。area_level = 'ward' は政令指定都市の区と特別区です。両方を足すと二重に数えます。

出典: 総務省統計局 令和5年住宅・土地統計調査。
https://www.e-stat.go.jp/stat-search/database?statdisp_id=0004021668

## 補足: housing_survey.households_by_income_class_and_tenure_and_city

令和5年住宅・土地統計調査の、全国・都道府県・市区町村別の主世帯数を、世帯の年間収入階級（10区分）と住宅の所有の関係（持ち家・公営の借家・UR・公社の借家・民営借家・給与住宅）で分けた表。
縦持ちで、1地域 = 所有の関係7区分 × 年収11区分（総数を含む）。
2023年10月1日現在。
住宅・土地統計調査は標本調査で、値は推定値（10世帯単位に丸めてある）。
都道府県の全域を覆うのは都道府県の行だけで、市区町村の行を足しても都道府県の値にはならない。
area_level が municipality の行（政令指定都市は市全体、東京の23区は特別区部 13100）と ward の行（政令指定都市の区・特別区）を両方足すと二重に数える。
原典の「-」（該当する数字が無い、または得られない）は households が NULL になる。

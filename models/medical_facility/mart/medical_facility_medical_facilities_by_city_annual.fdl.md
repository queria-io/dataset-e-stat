---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: medical_facility.medical_facilities_by_city_annual
title:
  ja: 病院・診療所の数と病床数（市区町村・二次医療圏別）
  en: Number of hospitals and clinics and number of beds (by municipality and secondary
    medical area)
description:
  ja: '医療施設調査の病院・一般診療所・歯科診療所の数と病床数を、都道府県・二次医療圏・市区町村ごとに年1行で持つテーブルです。2008年から（2013年を除く）です。


    - 3つの粒度が同じ列に並ぶので、area_level で絞ってから合計してください

    - 政令指定都市は区の行だけです

    - 再掲の列はほかの列の内訳です'
  en: 'The number of hospitals, general clinics, and dental clinics, and the number
    of beds, in the Survey of Medical Institutions, by prefecture, secondary medical
    area, and municipality, one row per year. It covers 2008 onward, except 2013.


    - The 3 granularities are in the same column, so filter by area_level before you
    sum.

    - Designated cities have only ward rows.

    - The columns shown again are breakdowns of other columns.'
topics:
- e-stat
- 医療施設調査
- 病院
- 診療所
- 一般診療所
- 歯科診療所
- 病床
- 病床数
- 二次医療圏
- 医療
- 市区町村
- 都道府県
temporal_coverage:
  start: '2008'
  end: '2024'
sources:
- statistics-00450021
columns:
- name: survey_year
  title:
    ja: 調査年
    en: Survey year
  description:
    ja: 調査年。毎年10月1日現在。2008〜2024年で、2013年は無い（原典の市町村別の表が崩れているため取り込まない）
    en: Survey year. As of October 1 each year. 2008-2024, without 2013 (not ingested
      because the municipal tables in the original are broken)
- name: survey_kind
  title:
    ja: 調査の種類
    en: Survey type
  description:
    ja: 'static=静態調査の年（3年ごと: 2008・2011・2014・2017・2020・2023年）、dynamic=動態調査だけの年。施設数・病床数はどちらの年も10月1日現在の全数で、そのまま年で並べて比べられる'
    en: 'static=year of the static survey (every 3 years: 2008, 2011, 2014, 2017,
      2020, 2023), dynamic=year with only the dynamic survey. The numbers of facilities
      and beds are complete counts as of October 1 in both kinds of year, and can
      be compared as they are across years'
- name: area_level
  title:
    ja: 地域の粒度
    en: Area granularity
  description:
    ja: prefecture=都道府県（47）、medical_area=二次医療圏（330〜349）、municipality=市区町村（1,892〜1,956）。3つの粒度がそれぞれ全域を1回ずつ覆う。絞らずに合計すると3倍に数える
    en: prefecture=prefecture (47), medical_area=secondary medical area (330-349),
      municipality=municipality (1,892-1,956). Each of the 3 granularities covers
      the whole area exactly once. Summing without filtering counts 3 times
- name: area_code
  title:
    ja: 標準地域コード（5桁）
    en: Standard area code (5 digits)
  description:
    ja: 統計に用いる標準地域コード（5桁）。都道府県は 13000 のように末尾が 000。二次医療圏の行は NULL。市区町村はその年のコードで、合併で無くなった市町村のコードも入る（2024年に無いコードは2008年で94、2023年で7）。全国地方公共団体コード（6桁）とは別体系
    en: 'Standard area code used in statistics (5 digits). Prefectures end in 000,
      such as 13000. NULL for secondary medical area rows. Municipalities use the
      code of that year, including codes of municipalities that ceased to exist through
      mergers (codes not existing in 2024: 94 in 2008 and 7 in 2023). A different
      system from the local government code (6 digits)'
  entity: jp.city
- name: area_name
  title:
    ja: 地域名
    en: Area name
  description:
    ja: 地域の名称。政令指定都市は区ごとの行（中央区・北区など）で、市の行は無い。区名だけでは市が分からないので area_code で見分ける
    en: Name of the area. Designated cities have rows per ward ("中央区" (Chuo Ward),
      "北区" (Kita Ward), etc.) and no city row. The ward name alone does not identify
      the city, so distinguish by area_code
- name: prefecture_code
  title:
    ja: 都道府県コード（2桁）
    en: Prefecture code (2 digits)
  description:
    ja: 都道府県コード（2桁）。どの粒度の行にも入る
    en: Prefecture code (2 digits). Filled for rows of every granularity
  entity: jp.prefecture
- name: medical_area_code
  title:
    ja: 二次医療圏コード（4桁）
    en: Secondary medical care area code (4 digits)
  description:
    ja: 二次医療圏のコード（4桁、先頭2桁が都道府県）。二次医療圏と市区町村の行に入り、都道府県の行は NULL。市区町村の行にはその市区町村が属する圏が入る。圏の区切りとコードは医療計画の見直しで変わる（圏の数は2008年の348から2024年の330まで）ので、年をまたいで圏を突き合わせるときは名称と構成市区町村も確かめる
    en: Secondary medical care area code (4 digits, first 2 digits are the prefecture).
      Filled in rows for secondary medical care areas and municipalities; NULL in
      prefecture rows. Municipality rows contain the area to which the municipality
      belongs. Area boundaries and codes change with revisions of medical care plans
      (the number of areas went from 348 in 2008 to 330 in 2024), so when matching
      areas across years, also check the name and member municipalities
- name: medical_area_name
  title:
    ja: 二次医療圏名
    en: Secondary medical care area name
  description:
    ja: 二次医療圏の名称（南渡島・札幌 など）
    en: Secondary medical care area name ("南渡島" (Minami-Oshima), "札幌" (Sapporo), etc.)
- name: hospitals
  title:
    ja: 病院数
    en: Number of hospitals
  description:
    ja: 病院数（病床20床以上）。精神科病院 + 結核療養所 + 一般病院
    en: Number of hospitals (20 or more beds). Psychiatric hospitals + tuberculosis
      sanatoriums + general hospitals
- name: psychiatric_hospitals
  title:
    ja: 精神科病院数
    en: Number of psychiatric hospitals
  description:
    ja: 精神科病院数
    en: Number of psychiatric hospitals
- name: tuberculosis_sanatoriums
  title:
    ja: 結核療養所数
    en: Number of tuberculosis sanatoriums
  description:
    ja: 結核療養所数。原典の表に区分があるのは2012年まで。2014年以降は NULL
    en: Number of tuberculosis sanatoriums. The category exists in the original tables
      only through 2012. NULL from 2014
- name: general_hospitals
  title:
    ja: 一般病院数
    en: Number of general hospitals
  description:
    ja: 一般病院数
    en: Number of general hospitals
- name: general_hospitals_with_long_term_care_beds
  title:
    ja: 療養病床を有する一般病院数
    en: Number of general hospitals with long-term care beds
  description:
    ja: 療養病床を有する一般病院数（一般病院の再掲）
    en: Number of general hospitals with long-term care beds (also counted under general
      hospitals)
- name: regional_support_hospitals
  title:
    ja: 地域医療支援病院数
    en: Number of regional medical care support hospitals
  description:
    ja: 地域医療支援病院数（病院の再掲）
    en: Number of regional medical care support hospitals (also included in hospitals)
- name: emergency_hospitals
  title:
    ja: 救急告示病院数
    en: Number of emergency hospitals
  description:
    ja: 救急告示病院数（病院の再掲）
    en: Number of designated emergency hospitals (also counted under hospitals)
- name: hospital_beds
  title:
    ja: 病院の病床数
    en: Number of hospital beds
  description:
    ja: 病院の病床数。精神・感染症・結核・療養・一般の5種の和
    en: 'Number of hospital beds. Sum of the 5 types: psychiatric, infectious disease,
      tuberculosis, long-term care and general'
- name: psychiatric_beds
  title:
    ja: 精神病床数
    en: Number of psychiatric beds
  description:
    ja: 病院の精神病床数
    en: Number of psychiatric beds in hospitals
- name: infectious_beds
  title:
    ja: 感染症病床数
    en: Number of infectious disease beds
  description:
    ja: 病院の感染症病床数
    en: Number of infectious disease beds in hospitals
- name: tuberculosis_beds
  title:
    ja: 結核病床数
    en: Number of tuberculosis beds
  description:
    ja: 病院の結核病床数
    en: Number of tuberculosis beds in hospitals
- name: long_term_care_beds
  title:
    ja: 療養病床数
    en: Number of long-term care beds
  description:
    ja: 病院の療養病床数
    en: Number of long-term care beds in hospitals
- name: general_beds
  title:
    ja: 一般病床数
    en: Number of general beds
  description:
    ja: 病院の一般病床数
    en: Number of general beds in hospitals
- name: regional_support_hospital_beds
  title:
    ja: 地域医療支援病院の病床数
    en: Number of beds in regional medical care support hospitals
  description:
    ja: 地域医療支援病院の病床数（病院の病床数の再掲）
    en: Number of beds in regional medical care support hospitals (also included in
      hospital bed counts)
- name: general_clinics
  title:
    ja: 一般診療所数
    en: Number of general clinics
  description:
    ja: 一般診療所数。有床 + 無床
    en: Number of general clinics. With beds + without beds
- name: general_clinics_with_beds
  title:
    ja: 有床の一般診療所数
    en: Number of general clinics with beds
  description:
    ja: 有床の一般診療所数
    en: Number of general clinics with beds
- name: general_clinics_with_long_term_care_beds
  title:
    ja: 療養病床を有する一般診療所数
    en: Number of general clinics with long-term care beds
  description:
    ja: 療養病床を有する一般診療所数（有床の一般診療所の再掲）
    en: Number of general clinics with long-term care beds (also counted under general
      clinics with beds)
- name: general_clinics_without_beds
  title:
    ja: 無床の一般診療所数
    en: Number of general clinics without beds
  description:
    ja: 無床の一般診療所数
    en: Number of general clinics without beds
- name: general_clinic_beds
  title:
    ja: 一般診療所の病床数
    en: Number of beds in general clinics
  description:
    ja: 一般診療所の病床数
    en: Number of beds in general clinics
- name: general_clinic_long_term_care_beds
  title:
    ja: 一般診療所の療養病床数
    en: Number of long-term care beds in general clinics
  description:
    ja: 一般診療所の療養病床数（一般診療所の病床数の再掲）
    en: Long-term care beds in general clinics (restatement of the number of beds
      in general clinics)
- name: dental_clinics
  title:
    ja: 歯科診療所数
    en: Number of dental clinics
  description:
    ja: 歯科診療所数。有床 + 無床
    en: Number of dental clinics. With beds + without beds
- name: dental_clinics_with_beds
  title:
    ja: 有床の歯科診療所数
    en: Number of dental clinics with beds
  description:
    ja: 有床の歯科診療所数
    en: Number of dental clinics with beds
- name: dental_clinics_without_beds
  title:
    ja: 無床の歯科診療所数
    en: Number of dental clinics without beds
  description:
    ja: 無床の歯科診療所数
    en: Number of dental clinics without beds
---
# 医療施設調査 市区町村別の病院・診療所の数と病床数

病院・一般診療所・歯科診療所の数と病床数を、都道府県・二次医療圏・市区町村ごとに年1行で
収録した表です。2008年から2024年まで（2013年を除く）の36,660行で、毎年10月1日現在の数です。

| テーブル | 内容 | 主なカラム |
|---------|------|-----------|
| medical_facilities_by_city_annual | 地域別の病院数（種類別）・病床数（種類別）・一般診療所数（有床・無床）・歯科診療所数 | survey_year / survey_kind / area_level / area_code / area_name / prefecture_code / medical_area_code / medical_area_name / hospitals / hospital_beds / general_clinics / dental_clinics ほか |

都道府県・二次医療圏・市区町村が同じ表に並び、どの粒度も全域を1回ずつ覆います。
`area_level` で1つに絞ってから合計します。市区町村の行には、その市区町村が属する二次医療圏の
コードと名称が入ります。政令指定都市は区ごとの行だけで、市の行はありません。市でまとめるときは
`soumu.code.municipalities` の `city_code` で区を束ねます。

```sql
-- 2024年の人口10万人あたりの病院の病床数（二次医療圏別、上位10）
SELECT f.medical_area_name, f.hospital_beds,
       f.hospital_beds * 100000.0 / SUM(c.population) AS beds_per_100k
FROM e_stat.medical_facility.medical_facilities_by_city_annual f
JOIN e_stat.medical_facility.medical_facilities_by_city_annual m
    ON m.survey_year = f.survey_year AND m.area_level = 'municipality'
    AND m.medical_area_code = f.medical_area_code
JOIN e_stat.census.population_and_households_by_city_2025 c ON c.area = m.area_code
WHERE f.survey_year = 2024 AND f.area_level = 'medical_area'
GROUP BY ALL
ORDER BY beds_per_100k DESC
LIMIT 10;
```

人口は区の再編（浜松市、2024年）を反映した令和7年の population_and_households_by_city_2025 と結合します。
令和2年の population_and_households_by_city_2020 では浜松市の新しい区のコードが当たらず、西部の人口が欠けます。

`area_code` は各年の標準地域コード（5桁）のままで、6桁の全国地方公共団体コードとは別体系です。合併で無くなった市町村の行は、今の
`soumu.code.municipalities` とはつながりません。`survey_kind` は静態調査の年（3年ごと）と動態調査だけの
年を分けますが、施設数・病床数はどちらの年も全数なので、そのまま年で並べられます。

2013年（平成25年）は取り込んでいません。e-Stat の市町村別の表で市町村と値の対応が崩れていて
（宇都宮市の病院数が前後の年の31に対して5など）、市町村の和が都道府県の値に合わないためです。

この表は毎日の更新（CI）では e-Stat から取らず、手元で1回だけ取り込んでいます
（下の「手元で1回だけ取り込む統計表」）。

出典: 厚生労働省 医療施設調査。https://www.e-stat.go.jp/statistics/00450021

## 補足: medical_facility.medical_facilities_by_city_annual

収録は2008年〜2024年（2013年を除く16年）、36,660行。
毎年10月1日現在の数で、病院は病床の種類別、一般診療所は有床・無床別に持つ。
地域は都道府県・二次医療圏・市区町村の3つの粒度が同じ表に並ぶ。
どの粒度も全域を1回ずつ覆い、市区町村の和は二次医療圏・都道府県の値に一致する。
「再掲」の列（療養病床を有する一般病院・地域医療支援病院・救急告示病院など）はほかの列の内訳なので、足すと二重に数える。
原典の「-」（該当なし）は0にしてある。
出典: 厚生労働省 医療施設調査（二次医療圏・市区町村別の病院数・病床数と一般診療所数・歯科診療所数・病床数の表）。

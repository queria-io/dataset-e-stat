---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: household_structure.expenditure_by_income_class
title:
  ja: 年間収入階級別 1世帯当たり1か月間の消費支出（2019年全国家計構造調査）
  en: Monthly consumption expenditure per household by annual income class (2019 National
    Survey of Family Income, Consumption and Wealth)
description:
  ja: '2019年全国家計構造調査の、総世帯の1か月の消費支出と10大費目を、年間収入階級別に持つテーブルです。全国の値です。


    - 再掲の収入階級（is_reclassified）を除いてから合計してください

    - 消費支出と10大費目が同じ列に並びます'
  en: 'The monthly consumption expenditure of all households and its 10 major categories
    in the 2019 National Survey of Family Income, Consumption and Wealth, by annual
    income class. Values are for the whole country.


    - Remove the reclassified income classes (is_reclassified) before you sum.

    - Consumption expenditure and the 10 major categories are in the same column.'
topics:
- e-stat
- 全国家計構造調査
- 家計
- 消費支出
- 年収
- 年間収入階級
- 10大費目
primary_key:
- area_code
- year
- income_class_code
- is_reclassified
- item_code
sources:
- id: dbview-0003424577
  url: https://www.e-stat.go.jp/dbview?sid=0003424577
columns:
- name: area_code
  title:
    ja: 地域コード（5桁）
    en: Area code (5 digits)
  description:
    ja: 標準地域コード。全国 00000 だけ
    en: Standard area code. Only 00000 for the whole country
  entity: jp.city
- name: area_name
  title:
    ja: 地域名
    en: Area name
- name: year
  title:
    ja: 調査年
    en: Survey year
  description:
    ja: 西暦4桁（2019）
    en: 4-digit Western year (2019)
- name: income_class_code
  title:
    ja: 年間収入階級コード
    en: Annual income class code
  description:
    ja: 00 平均、01 100万円未満 〜 40 2000万円以上の40区分、R1〜R3 は再掲。足し上げるときは is_reclassified が false
      の 01〜40 だけを使う
    en: 00 average, 01 under 1 million yen to 40 20 million yen or more in 40 classes,
      R1-R3 are regroupings. When summing, use only 01-40 where is_reclassified is
      false
- name: income_class
  title:
    ja: 年間収入階級
    en: Annual income class
- name: income_lower
  title:
    ja: 年間収入階級の下限（万円）
    en: Lower limit of annual income class (ten thousand yen)
  description:
    ja: この金額以上。平均の行は NULL
    en: This amount or more. NULL for average rows
- name: income_upper
  title:
    ja: 年間収入階級の上限（万円）
    en: Upper limit of annual income class (ten thousand yen)
  description:
    ja: この金額未満。2000万円以上・1500万円以上（R3）と平均の行は NULL
    en: Less than this amount. NULL for the "2000万円以上" (20 million yen or more), "1500万円以上"
      (R3) (15 million yen or more, R3), and average rows
- name: is_reclassified
  title:
    ja: 再掲か
    en: Whether it is a repeated listing
  description:
    ja: R1〜R3 の再掲の行は true。01〜40 の一部を束ねたもの
    en: true for R1-R3 regrouping rows. They bundle part of 01-40
- name: item_code
  title:
    ja: 収支項目コード
    en: Revenue and expenditure item code
  description:
    ja: 2101 消費支出、210101 食料、210102 住居、210103 光熱・水道、210104 家具・家事用品、210105 被服及び履物、210106
      保健医療、210107 交通・通信、210108 教育、210109 教養娯楽、210110 その他の消費支出。10大費目の和は消費支出と最大2円ずれる
    en: 2101 consumption expenditure, 210101 food, 210102 housing, 210103 fuel, light
      and water charges, 210104 furniture and household utensils, 210105 clothing
      and footwear, 210106 medical care, 210107 transportation and communication,
      210108 education, 210109 culture and recreation, 210110 other consumption expenditures.
      The sum of the 10 major categories differs from consumption expenditure by up
      to 2 yen
- name: item_name
  title:
    ja: 収支項目
    en: Revenue and expenditure item
- name: item_parent
  title:
    ja: 上位の収支項目コード
    en: Parent income and expenditure item code
  description:
    ja: 10大費目は 2101（消費支出）、消費支出の行は NULL
    en: The 10 major expense categories are 2101 (consumption expenditure); NULL in
      consumption expenditure rows
- name: expenditure
  title:
    ja: 支出額（円）
    en: Amount spent (yen)
  description:
    ja: 1世帯当たり1か月間の支出（円）
    en: Monthly expenditure per household (yen)
- name: sample_households
  title:
    ja: 集計世帯数（概数）
    en: Number of tabulated households (approximate)
  description:
    ja: 集計に使った標本の世帯数。10世帯単位の概数
    en: Number of sample households used in aggregation. Approximate figure in units
      of 10 households
- name: households
  title:
    ja: 世帯数分布（推計世帯数）
    en: Distribution of households (estimated number)
  description:
    ja: 抽出率で調整した推計世帯数（世帯）。比率ではない。平均（00）の行が全体の 51,229,953世帯で、01〜40 の和（51,229,954世帯）と1世帯の差で一致する。01〜40
      の expenditure をこれで加重平均すると平均（00）の値になる。11項目の行に同じ値が入るので、足すときは item_code を1つに絞る
    en: Estimated number of households adjusted by the sampling rate (households).
      Not a ratio. The average (00) row is the total 51,229,953 households, matching
      the sum of 01~40 (51,229,954 households) with a difference of 1 household. A
      weighted average of expenditure for 01~40 using this gives the value of the
      average (00). Rows for 11 items hold the same value, so narrow item_code to
      one when summing
- name: household_members
  title:
    ja: 世帯人員（人）
    en: Household members (persons)
  description:
    ja: 1世帯当たりの平均世帯人員
    en: Average number of household members per household
- name: members_under_18
  title:
    ja: 18歳未満人員（人）
    en: Members under 18 (persons)
  description:
    ja: 1世帯当たりの平均
    en: Average per household
- name: members_65_and_over
  title:
    ja: 65歳以上人員（人）
    en: Members aged 65 and over (persons)
  description:
    ja: 1世帯当たりの平均
    en: Average per household
- name: earners
  title:
    ja: 有業人員（人）
    en: Number of earners (persons)
  description:
    ja: 1世帯当たりの平均
    en: Average per household
- name: head_age
  title:
    ja: 世帯主の年齢（歳）
    en: Age of household head (years)
  description:
    ja: 世帯主の平均年齢
    en: Average age of the household head
---
# 全国家計構造調査 年間収入階級別の消費支出

| テーブル | 内容 | 主なカラム |
|---------|------|-----------|
| expenditure_by_income_class | 総世帯の1世帯当たり1か月間の消費支出と10大費目を、年間収入階級（44区分）で分けた表。全国。2019年 | income_class_code / income_class / income_lower / income_upper / is_reclassified / item_code / item_name / expenditure / households / household_members |

2019年全国家計構造調査 家計総合集計の統計表 0003424577 のうち、総世帯・全世帯・世帯主の性別平均の行です。
年間収入階級ごとに、世帯数分布（抽出率調整後の推計世帯数）と世帯人員などを列に持ちます。
世帯数分布は比率ではなく世帯の数で、平均（00）の行が全体の 51,229,953世帯、01〜40 の和（51,229,954世帯）と1世帯の差で一致します。

```sql
-- 年間収入階級別の消費支出と食料の割合
SELECT income_class, income_lower, income_upper,
    max(expenditure) FILTER (WHERE item_code = '2101') AS consumption,
    round(100.0 * max(expenditure) FILTER (WHERE item_code = '210101')
        / max(expenditure) FILTER (WHERE item_code = '2101'), 1) AS food_pct
FROM e_stat.household_structure.expenditure_by_income_class
WHERE NOT is_reclassified AND income_class_code <> '00'
GROUP BY income_class_code, income_class, income_lower, income_upper
ORDER BY income_class_code;
```

## 平均・再掲と内訳が同じ列に並ぶ

年間収入階級は平均（00）、40区分（01〜40）、再掲（R1〜R3）が同じ列にあります。収入階級を足し上げるときは
`NOT is_reclassified AND income_class_code <> '00'` で40区分に絞ります。収支項目も消費支出（2101）と
10大費目（210101〜210110）が同じ列にあるので、絞らずに足すと二重に数えます。households などの付帯値は
11項目の行に同じ値が入るので、世帯数を足すときは item_code を1つに絞ります。

出典: 総務省統計局 2019年全国家計構造調査。
https://www.e-stat.go.jp/dbview?sid=0003424577

## 補足: household_structure.expenditure_by_income_class

全国の値で、都道府県別の行は無い。
縦持ちで、44区分 × 11項目（消費支出と10大費目）の484行。
世帯区分は全世帯、世帯主の性別は平均。
年間収入階級（income_class_code）は 00 平均、01 100万円未満、02〜39 は100万円から2000万円まで50万円刻み、40 2000万円以上の40区分と、R1〜R3 の再掲（1000〜1250万円、1250〜1500万円、1500万円以上）。
再掲は 01〜40 の一部を束ねたものなので、収入階級を足し上げるときはis_reclassified が false の 01〜40 だけを使う。
収支項目（item_code）は 2101 消費支出と、その内訳の10大費目（210101 食料 〜 210110 その他の消費支出）。
10大費目の和と消費支出は円未満の丸めで最大2円ずれる。
同じ収入階級の付帯値（集計世帯数・世帯数分布・世帯人員・18歳未満人員・65歳以上人員・有業人員・世帯主の年齢）を列に持つ。
この値は収入階級ごとに1つで、11項目の行に同じ値が入る。
世帯数分布（households）は抽出率で調整した推計世帯数で、比率ではなく世帯の数。
01〜40 の消費支出をhouseholds で加重平均すると平均（00）の消費支出に一致する。
2019年の総世帯の消費支出は平均で月 237,091円。
収入階級別では 100万円未満の 104,417円から、1900〜1950万円の 586,217円まで。

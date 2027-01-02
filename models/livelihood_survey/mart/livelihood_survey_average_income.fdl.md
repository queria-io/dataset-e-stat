---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: livelihood_survey.average_income
title:
  ja: 平均所得金額・平均世帯人員の年次推移（国民生活基礎調査）
  en: Average income and household size by year (Comprehensive Survey of Living Conditions)
description:
  ja: |-
    国民生活基礎調査の、1世帯当たり・世帯人員1人当たり・等価の平均所得金額と平均可処分所得金額、有業人員1人当たり平均稼働所得金額、平均世帯人員、平均有業人員を、所得の年ごとに持つテーブルです。全国の値です。

    - year は所得の年で、調査年（survey_year）の前年です
    - 2019年の所得は調査をしていないので、その行はありません
    - 1993年までの平均可処分所得金額は、1985・1988・1991年だけにあります
  en: |-
    Average income per household, per household member and equivalized, average disposable income, average earned income per earner, average household size and average number of earners in the Comprehensive Survey of Living Conditions, by income year. Values are for the whole country.

    - year is the year the income was earned, the year before the survey year (survey_year).
    - The survey did not cover income in 2019, so that year has no row.
    - Before 1994, average disposable income is only for 1985, 1988 and 1991.
topics:
  - e-stat
  - 国民生活基礎調査
  - 所得
  - 可処分所得
  - 等価所得
  - 世帯人員
  - 年次推移
primary_key: [year]
sources:
  - id: dbview-0002137112
    url: https://www.e-stat.go.jp/dbview?sid=0002137112
columns:
  - name: year
    title:
      ja: 所得の年
      en: Year of income
    description:
      ja: 西暦4桁（1985〜2023）。調査年の前年の1〜12月の所得。2019年は無い。1994年は兵庫県、2010年は岩手県・宮城県・福島県、2011年は福島県、2015年は熊本県を除いた値
      en: 4-digit Western year (1985-2023). Income for January-December of the year before the survey year. There is no 2019. 1994 excludes Hyogo Prefecture, 2010 excludes Iwate, Miyagi and Fukushima prefectures, 2011 excludes Fukushima Prefecture, and 2015 excludes Kumamoto Prefecture
  - name: survey_year
    title:
      ja: 調査年
      en: Survey year
    description:
      ja: この値を載せた統計表の調査年（2024）。年次推移の表は調査年ごとに公表され、全行が同じ調査年の表の値
      en: Survey year (2024) of the statistical table carrying this value. Annual trend tables are published for each survey year, and all rows are values from the table of the same survey year
  - name: income_per_household
    title:
      ja: 1世帯当たり平均所得金額（万円）
      en: Average income per household (10,000 yen)
  - name: income_per_member
    title:
      ja: 世帯人員1人当たり平均所得金額（万円）
      en: Average income per household member (10,000 yen)
  - name: equivalent_income
    title:
      ja: 等価平均所得金額（万円）
      en: Mean equivalent income (10,000 yen)
    description:
      ja: 世帯の所得を世帯人員の平方根で割った値の平均
      en: Average of household income divided by the square root of the number of household members
  - name: disposable_income_per_household
    title:
      ja: 1世帯当たり平均可処分所得金額（万円）
      en: Average disposable income per household (10,000 yen)
    description:
      ja: 所得から税金・社会保険料を引いた額。金額不詳の世帯を除いた平均。2018年から算出方法が変わっている。1986・1987・1989・1990・1992・1993年は NULL
      en: Income minus taxes and social insurance premiums. Average excluding households of unknown amount. The calculation method changed from 2018. NULL for 1986, 1987, 1989, 1990, 1992, and 1993
  - name: disposable_income_per_member
    title:
      ja: 世帯人員1人当たり平均可処分所得金額（万円）
      en: Average disposable income per household member (10,000 yen)
    description:
      ja: 金額不詳の世帯を除いた平均なので、1世帯当たりの値を平均世帯人員で割った値とは合わない
      en: Because it is an average excluding households of unknown amount, it does not match the per-household value divided by the average number of household members
  - name: equivalent_disposable_income
    title:
      ja: 等価平均可処分所得金額（万円）
      en: Mean equivalent disposable income (10,000 yen)
  - name: earned_income_per_earner
    title:
      ja: 有業人員1人当たり平均稼働所得金額（万円）
      en: Average earned income per 1 earner (ten thousand yen)
    description:
      ja: 稼働所得は雇用者所得・事業所得・農耕畜産所得・家内労働所得の合計
      en: Earned income is the sum of employee income, business income, farming and livestock income, and piecework income at home
  - name: household_members
    title:
      ja: 平均世帯人員（人）
      en: Average household size (persons)
    description:
      ja: 所得票の調査対象の世帯の平均。まかない付きの寮・寄宿舎を含まないので、世帯票の平均世帯人員とは違う
      en: Average for households covered by the income questionnaire. Does not include dormitories or boarding houses with meals, so differs from the average household size in the household questionnaire
  - name: earners
    title:
      ja: 平均有業人員（人）
      en: Average number of earners (persons)
---
# 国民生活基礎調査 平均所得金額の年次推移

| テーブル | 内容 | 主なカラム |
|---------|------|-----------|
| average_income | 1世帯当たり・世帯人員1人当たり・等価の平均所得金額と平均可処分所得金額、平均世帯人員を所得の年ごとに並べた表。全国。1985〜2023年 | year / survey_year / income_per_household / income_per_member / equivalent_income / disposable_income_per_household / household_members / earners |

令和6年国民生活基礎調査 所得 年次推移 第1表（統計表 0002137112）の値です。
year は所得の年で、調査年の前年です。2024年の調査は2023年の所得を聞いています。

```sql
-- 1世帯当たりと世帯人員1人当たりの平均所得金額
SELECT year, income_per_household, income_per_member, household_members
FROM e_stat.livelihood_survey.average_income
ORDER BY year;
```

## 欠けている年と値

2020年の調査は行われなかったので、2019年の所得の行はありません。
平均可処分所得金額は、1993年までは大規模調査の年（1985・1988・1991年）だけにあります。
1994年は兵庫県、2010年は岩手県・宮城県・福島県、2011年は福島県、2015年は熊本県を除いた値です。

## 1世帯当たりと1人当たりの関係

世帯人員1人当たり平均所得金額は、1世帯当たり平均所得金額を平均世帯人員で割った値と、丸めの幅（2024年の表で最大0.40万円）で一致します。
平均可処分所得金額は金額不詳の世帯を除いた平均なので、この関係は成り立ちません。
可処分所得金額は2018年から算出方法が変わっています。

出典: 厚生労働省 令和6年国民生活基礎調査。
https://www.e-stat.go.jp/dbview?sid=0002137112

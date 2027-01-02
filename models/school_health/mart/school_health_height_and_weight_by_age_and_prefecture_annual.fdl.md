---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: school_health.height_and_weight_by_age_and_prefecture_annual
title:
  ja: 都道府県別の身長・体重の平均値（5〜17歳）
  en: Average height and weight by prefecture (ages 5 to 17)
description:
  ja: '学校保健統計調査の5〜17歳の身長・体重・座高の平均値と標準偏差を、都道府県別・男女別に1996年度から持つテーブルです。


    - 標本調査なので、都道府県どうしの小さな差を順位として読まないでください

    - 2020〜2023年度は測定時期が違い、ほかの年度と単純に比較できません'
  en: 'The mean and standard deviation of height, weight, and sitting height for ages
    5 to 17 from the School Health Statistics Survey, by prefecture and sex, since
    fiscal year 1996.


    - This is a sample survey, so do not read small differences between prefectures
    as rankings.

    - In fiscal years 2020 to 2023 the measurement period differed, so they cannot
    be compared simply with other fiscal years.'
topics:
- e-stat
- 学校保健統計調査
- 身長
- 体重
- 座高
- 発育
- 子ども
- 児童
- 生徒
- 都道府県
primary_key:
- year
- age
- sex_code
- area_code
sources:
- id: files-00400002
  url: https://www.e-stat.go.jp/stat-search/files?toukei=00400002
columns:
- name: year
  title:
    ja: 調査年度
    en: Survey fiscal year
  description:
    ja: 調査年度（西暦4桁）。1996〜2025。健康診断は例年4月1日〜6月30日（2020〜2023年度は年度末まで延長）
    en: Fiscal year of the survey (4-digit Western year). 1996-2025. Health checkups
      are normally April 1 to June 30 (extended to the end of the fiscal year in fiscal
      2020-2023)
- name: age
  title:
    ja: 年齢
    en: Age
  description:
    ja: 年齢（歳）。5〜17。各年度4月1日現在の満年齢
    en: Age (years). 5~17. Completed age as of April 1 of each fiscal year
- name: sex_code
  title:
    ja: 男女コード
    en: Sex code
  description:
    ja: 男女コード。1=男、2=女
    en: Sex code. 1=male, 2=female
- name: sex
  title:
    ja: 男女
    en: Sex
  description:
    ja: sex_code に対応する名称
    en: Name corresponding to sex_code
- name: area_code
  title:
    ja: 地域コード
    en: Area code
  description:
    ja: 地域コード（5桁）。00000=全国、XX000=都道府県
    en: Area code (5 digits). 00000=nationwide, XX000=prefecture
  entity: jp.prefecture
- name: area_name
  title:
    ja: 地域名
    en: Area name
  description:
    ja: 地域名（全国、北海道、青森県 など）
    en: Area name ("全国" (nationwide), "北海道" (Hokkaido), "青森県" (Aomori Prefecture),
      etc.)
- name: prefecture_code
  title:
    ja: 都道府県コード
    en: Prefecture code
  description:
    ja: 都道府県コード（2桁）。全国は NULL
    en: Prefecture code (2 digits). NULL for nationwide
  entity: jp.prefecture
- name: height_mean
  title:
    ja: 身長の平均値
    en: Mean height
  description:
    ja: 身長の平均値（cm）。小数1位
    en: Mean height (cm). 1 decimal place
- name: height_standard_deviation
  title:
    ja: 身長の標準偏差
    en: Standard deviation of height
  description:
    ja: 身長の標準偏差（cm）。小数2位
    en: Standard deviation of height (cm). 2 decimal places
- name: weight_mean
  title:
    ja: 体重の平均値
    en: Mean body weight
  description:
    ja: 体重の平均値（kg）。小数1位
    en: Mean body weight (kg). 1 decimal place
- name: weight_standard_deviation
  title:
    ja: 体重の標準偏差
    en: Standard deviation of body weight
  description:
    ja: 体重の標準偏差（kg）。小数2位
    en: Standard deviation of body weight (kg). 2 decimal places
- name: sitting_height_mean
  title:
    ja: 座高の平均値
    en: Mean sitting height
  description:
    ja: 座高の平均値（cm）。小数1位。2016年度以降は調査項目に無く NULL
    en: Mean sitting height (cm). 1 decimal place. Not a survey item from FY2016 onward,
      so NULL
- name: sitting_height_standard_deviation
  title:
    ja: 座高の標準偏差
    en: Standard deviation of sitting height
  description:
    ja: 座高の標準偏差（cm）。小数2位。2016年度以降は調査項目に無く NULL
    en: Standard deviation of sitting height (cm). 2 decimal places. Not a survey
      item from FY2016 onward, so NULL
---
# 学校保健統計調査（height_and_weight_by_age_and_prefecture_annual）

5〜17歳の身長・体重・座高の平均値と標準偏差を、都道府県別・年齢別・男女別に収録します。

- `e_stat.school_health.height_and_weight_by_age_and_prefecture_annual`: 37,440行

収録は1996〜2025年度です。年齢は各年度4月1日現在の満年齢です。

出典: [文部科学省 学校保健統計調査](https://www.e-stat.go.jp/stat-search/files?toukei=00400002)

## 17歳の身長の推移

```sql
SELECT year, sex, height_mean
FROM e_stat.school_health.height_and_weight_by_age_and_prefecture_annual
WHERE area_code = '00000' AND age = 17
ORDER BY sex_code, year
```

17歳の全国平均は30年度を通じて男子170.6〜170.9cm、女子157.8〜158.1cmに収まります。

## 標本調査であること

在学者から抜いた標本の集計です。2006〜2025年度の表の注では、1県あたりの調査対象者は1つの年齢・男女で186〜1,284人です。都道府県の平均値の年度差や県どうしの差は標準偏差（身長で4〜9cm）に比べて小さいことが多く、標本の誤差の内側にある差を順位として読まないでください。

## 測定時期が違う年度

健康診断は例年4月1日〜6月30日に行いますが、2020〜2023年度は新型コロナウイルス感染症の影響で年度末まで延長されました。成長の早い時期に測定時期がずれるので、ほかの年度と単純に比較できません。11歳男子の全国の体重は2019年度38.7kg、2020年度40.4kg、2021年度39.6kgです。

## 欠けている値

座高は2015年度を最後に調査項目から外れたので、2016年度以降は NULL です。2011年度の岩手県・宮城県・福島県は東日本大震災の影響で調査していないため、すべての値が NULL です。

## 丸め

1999・2000・2011年度の原典ファイルには表示より細かい桁を持つセルがあり、公表の桁（平均値は小数1位、標準偏差は小数2位）に四捨五入しています。

## 補足: 学校保健統計調査 都道府県別の身長・体重（school_health スキーマ）

| テーブル | 内容 | 主なカラム |
|---------|------|-----------|
| height_and_weight_by_age_and_prefecture_annual | 身長・体重・座高の平均値と標準偏差。都道府県別・年齢（5〜17歳）別・男女別。1996〜2025年度 | year / age / sex_code / area_code / area_name / prefecture_code / height_mean / height_standard_deviation / weight_mean / weight_standard_deviation / sitting_height_mean / sitting_height_standard_deviation |

文部科学省の学校保健統計調査のうち、都道府県表の「都道府県別 身長・体重の平均値及び標準偏差」です。
年度・年齢・男女・地域（全国と47都道府県）ごとに1行で、37,440行です。年齢は各年度4月1日現在の満年齢です。

## 補足: school_health.height_and_weight_by_age_and_prefecture_annual

年齢は5〜17歳（各年度4月1日現在の満年齢）、地域は全国と47都道府県。
収録は1996年度〜2025年度の30年度、37,440行。
2025年度の全国の17歳の身長は男 170.6cm・女 157.9cm（1996年度 170.9cm・158.1cm）。
2020〜2023年度は新型コロナウイルス感染症の影響で、例年4〜6月に行う健康診断を年度末まで延長して実施した。

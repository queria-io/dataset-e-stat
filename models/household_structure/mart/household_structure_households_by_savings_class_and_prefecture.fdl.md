---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: household_structure.households_by_savings_class_and_prefecture
title:
  ja: 貯蓄現在高階級別の世帯数分布と1世帯当たりの貯蓄・負債・資産・年間収入（2024年全国家計構造調査）
  en: Household distribution and savings, liabilities, assets and annual income per
    household by savings class (2024 National Survey of Family Income, Consumption
    and Wealth)
description:
  ja: '2024年全国家計構造調査の、貯蓄現在高階級（平均と19区分）別の世帯数分布と、1世帯当たりの貯蓄・負債・資産・年間収入を持つテーブルです。全国と都道府県の、総世帯・二人以上の世帯・単身世帯の値です。


    - 世帯数分布（households）は加重平均のウエイトで、世帯の数を推計したものではありません。割合の計算に使ってください

    - 平均（00）と19区分、総世帯と二人以上・単身が同じ列に並びます'
  en: 'The distribution of households and the savings, liabilities, assets and annual
    income per household in the 2024 National Survey of Family Income, Consumption
    and Wealth, by savings class (the average and 19 classes). Values are for the
    whole country and prefectures, for all households, households with two or more
    persons, and one-person households.


    - The household distribution (households) is a weight for averages, not an estimate
    of the number of households. Use it to calculate shares.

    - The average (00) and the 19 classes are in the same column, and so are all households,
    two-or-more-person households and one-person households.'
primary_key:
- area_code
- household_type_code
- savings_class_code
topics:
- e-stat
- 全国家計構造調査
- 家計
- 貯蓄
- 貯蓄現在高
- 負債
- 資産
sources:
- id: dbview-0004068049
  url: https://www.e-stat.go.jp/dbview?sid=0004068049
columns:
- name: area_code
  title:
    ja: 地域コード
    en: Area code
  description:
    ja: 5桁の標準地域コード。全国 00000、都道府県 01000〜47000
    en: 5-digit standard area code. 00000 for the whole country, 01000-47000 for prefectures
  entity: jp.prefecture
- name: area_name
  title:
    ja: 地域名
    en: Area name
- name: area_level
  title:
    ja: 地域の区分
    en: Area level
  description:
    ja: national 全国、prefecture 都道府県
    en: national or prefecture
- name: year
  title:
    ja: 調査年
    en: Survey year
  description:
    ja: 西暦4桁（2024）
    en: 4-digit Western year (2024)
- name: household_type_code
  title:
    ja: 世帯の種類コード
    en: Household type code
  description:
    ja: 0 総世帯、1 二人以上の世帯、2 単身世帯。総世帯は 1 と 2 の合計
    en: 0 all households, 1 households with two or more persons, 2 one-person households.
      All households are the sum of 1 and 2
- name: household_type
  title:
    ja: 世帯の種類
    en: Household type
- name: savings_class_code
  title:
    ja: 貯蓄現在高階級コード
    en: Savings class code
  description:
    ja: 00 平均、01 25万円未満 〜 19 10000万円（1億円）以上の19区分
    en: 00 average, and 19 classes from 01 (under 250,000 yen) to 19 (100 million
      yen or more)
- name: savings_class
  title:
    ja: 貯蓄現在高階級
    en: Savings class
- name: savings_lower
  title:
    ja: 貯蓄現在高階級の下限
    en: Lower limit of savings class
  description:
    ja: 単位は万円。この金額以上。平均の行は NULL
    en: In 10,000 yen. This amount or more. NULL for average rows
- name: savings_upper
  title:
    ja: 貯蓄現在高階級の上限
    en: Upper limit of savings class
  description:
    ja: 単位は万円。この金額未満。10000万円以上と平均の行は NULL
    en: In 10,000 yen. Less than this amount. NULL for the "10000万円以上" (100 million
      yen or more) and average rows
- name: sample_households
  title:
    ja: 集計世帯数
    en: Number of tabulated households
  description:
    ja: 集計に使った標本の世帯数の概数。平均（00）の行だけにあり、ほかは NULL
    en: Approximate number of sample households used in the tabulation. Only in average
      (00) rows, NULL in other rows
- name: households
  title:
    ja: 世帯数分布
    en: Distribution of households
  description:
    ja: 階級の値を加重平均するためのウエイト。世帯の数を推計したものではない。01〜19 の和は平均（00）の行と最大4の差で一致する。標本の無い階級は NULL
    en: Weight for averaging the values of classes. It is not an estimate of the number
      of households. The sum of 01-19 matches the average (00) row within 4. NULL
      for classes with no sample
- name: savings_per_household_yen
  title:
    ja: 1世帯当たり貯蓄現在高
    en: Savings per household
  description:
    ja: 千円単位の公表値を円に直した値。標本の少ない階級は NULL
    en: Published values in thousands of yen, converted to yen. NULL for classes with
      few samples
- name: liabilities_per_household_yen
  title:
    ja: 1世帯当たり負債現在高
    en: Liabilities per household
  description:
    ja: 千円単位の公表値を円に直した値。標本の少ない階級は NULL
    en: Published values in thousands of yen, converted to yen. NULL for classes with
      few samples
- name: assets_per_household_yen
  title:
    ja: 1世帯当たり資産現在高
    en: Assets per household
  description:
    ja: 千円単位の公表値を円に直した値。標本の少ない階級は NULL
    en: Published values in thousands of yen, converted to yen. NULL for classes with
      few samples
- name: income_per_household_yen
  title:
    ja: 1世帯当たり年間収入額
    en: Annual income per household
  description:
    ja: 千円単位の公表値を円に直した値。標本の少ない階級は NULL
    en: Published values in thousands of yen, converted to yen. NULL for classes with
      few samples
---
# 全国家計構造調査 貯蓄現在高階級別の世帯

| テーブル | 内容 | 主な列 |
|---------|------|-----------|
| households_by_savings_class_and_prefecture | 貯蓄現在高階級（平均と19区分）別の世帯数分布と、1世帯当たりの貯蓄・負債・資産・年間収入。全国と都道府県、総世帯・二人以上の世帯・単身世帯。2024年 | area_code / household_type_code / savings_class_code / savings_lower / savings_upper / households / savings_per_household_yen |

2024年全国家計構造調査 所得資産集計の統計表 0004068049（第6-105表）のうち、全世帯・世帯主の性別平均で、全国と都道府県の行です。

```sql
-- 都道府県別の、貯蓄現在高2000万円以上の世帯の割合
SELECT area_name,
    round(100.0 * sum(households) FILTER (WHERE savings_lower >= 2000) / sum(households), 1) AS share_pct
FROM e_stat.household_structure.households_by_savings_class_and_prefecture
WHERE area_level = 'prefecture' AND household_type_code = '0' AND savings_class_code <> '00'
GROUP BY area_name
ORDER BY share_pct DESC;
```

## 世帯数分布の使い方

世帯数分布（households）は、階級の値を加重平均するためのウエイトです。原典は「当該世帯属性の世帯数を推計したものではない」と注記しているので、
世帯の数としてではなく、割合を計算するときに使ってください。01〜19 の和は平均（00）の行と、丸めの範囲（最大4世帯）で一致します。
平均（00）と19区分、総世帯（0）と二人以上（1）・単身（2）が同じ列にあるので、足すときはどちらかに絞ります。

標本調査なので、都道府県の単身世帯のように標本の少ない行はぶれが大きくなります。標本の無い階級は households が NULL、
標本の少ない階級は1世帯当たりの額が NULL です。集計に使った標本の世帯数（sample_households）は平均（00）の行だけにあります。

出典: 総務省統計局 2024年（令和6年）全国家計構造調査。
https://www.e-stat.go.jp/dbview?sid=0004068049

---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: household_structure.assets_by_type_and_tenure
title:
  ja: 住居の所有関係別の1世帯当たり資産・負債（2024年全国家計構造調査）
  en: Assets and liabilities per household by housing tenure (2024 National Survey of Family Income, Consumption and Wealth)
description:
  ja: |-
    2024年全国家計構造調査の、現住居の所有関係（持ち家・民営借家・公営借家など）別の1世帯当たりの資産・負債の額を持つテーブルです。全国の総世帯・二人以上の世帯・単身世帯の値で、貯蓄現在高・負債現在高・住宅と宅地の額と、その内訳があります。

    - 平均と内訳、借家とその内訳が同じ列に並びます
    - 世帯数分布（households）は加重平均のウエイトで、世帯の数を推計したものではありません
  en: |-
    Assets and liabilities per household by tenure of the current dwelling (owned, privately rented, publicly rented and so on) in the 2024 National Survey of Family Income, Consumption and Wealth. Values are national, for all households, households with two or more persons, and one-person households. They cover savings, liabilities, and housing and land, with breakdowns.

    - Averages and breakdowns are in the same column, and so are rented dwellings and their breakdown.
    - The household distribution (households) is a weight for averages, not an estimate of the number of households.
primary_key: [household_type_code, tenure_code, asset_type_code]
topics:
  - e-stat
  - 全国家計構造調査
  - 家計
  - 貯蓄
  - 負債
  - 資産
  - 持ち家
  - 借家
sources:
  - id: dbview-0004056055
    url: https://www.e-stat.go.jp/dbview?sid=0004056055
columns:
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
      ja: 0 総世帯、1 二人以上の世帯、2 単身世帯
      en: 0 all households, 1 households with two or more persons, 2 one-person households
  - name: household_type
    title:
      ja: 世帯の種類
      en: Household type
  - name: tenure_code
    title:
      ja: 現住居の所有関係コード
      en: Tenure code
    description:
      ja: 0 平均、1 持ち家、2 借家（21〜24 の合計）、21 民営借家、22 公営借家、23 都市再生機構・公社等借家、24 給与住宅、3 寮・寄宿舎
      en: 0 average, 1 owned, 2 rented (total of 21-24), 21 privately rented, 22 publicly rented, 23 rented from the Urban Renaissance Agency or public corporations, 24 company housing, 3 dormitory
  - name: tenure
    title:
      ja: 現住居の所有関係
      en: Tenure
  - name: asset_type_code
    title:
      ja: 資産・負債の種類コード
      en: Asset and liability type code
    description:
      ja: 21 が貯蓄現在高、22 が負債現在高、3 が住宅・宅地、4 が純資産総額。桁の多いコードは、先頭の桁が同じコードの内訳
      en: 21 is savings, 22 is liabilities, 3 is housing and land, and 4 is total net assets. A longer code is a breakdown of the code with the same leading digits
  - name: asset_type
    title:
      ja: 資産・負債の種類
      en: Asset and liability type
  - name: sample_households
    title:
      ja: 集計世帯数
      en: Number of tabulated households
    description:
      ja: 集計に使った標本の世帯数の概数。資産・負債の種類によらず同じ値が入る
      en: Approximate number of sample households used in the tabulation. The same value is in every asset and liability type
  - name: households
    title:
      ja: 世帯数分布
      en: Distribution of households
    description:
      ja: 加重平均のウエイト。世帯の数を推計したものではない。資産・負債の種類によらず同じ値が入る
      en: Weight for averages. It is not an estimate of the number of households. The same value is in every asset and liability type
  - name: amount_per_household_yen
    title:
      ja: 1世帯当たりの額
      en: Amount per household
    description:
      ja: 千円単位の公表値を円に直した値。負債の行も正の値。純金融資産は負になりうる。該当する世帯が無いか公表されていない行は NULL
      en: Published values in thousands of yen, converted to yen. Liabilities are positive values. Net financial assets can be negative. NULL when there are no applicable households or the value is not published
---
# 全国家計構造調査 住居の所有関係別の資産・負債

| テーブル | 内容 | 主な列 |
|---------|------|-----------|
| assets_by_type_and_tenure | 現住居の所有関係（持ち家・民営借家・公営借家など）別の、1世帯当たりの資産・負債の額。全国の総世帯・二人以上の世帯・単身世帯。2024年 | household_type_code / tenure_code / asset_type_code / households / amount_per_household_yen |

2024年全国家計構造調査 所得資産集計の統計表 0004056055（第4-17表）のうち、全世帯・住宅ローン残高の平均の行です。

```sql
-- 住居の所有関係別の、1世帯当たり貯蓄現在高と負債現在高（万円）
SELECT tenure,
    round(max(amount_per_household_yen) FILTER (WHERE asset_type_code = '21') / 10000) AS savings,
    round(max(amount_per_household_yen) FILTER (WHERE asset_type_code = '22') / 10000) AS liabilities
FROM e_stat.household_structure.assets_by_type_and_tenure
WHERE household_type_code = '0'
GROUP BY tenure_code, tenure
ORDER BY tenure_code;
```

## 使うときの注意

- 所有関係の 0 平均、2 借家（21〜24 の合計）、資産・負債の種類の大分類と内訳が同じ列に並びます。足すときは同じ段の行に絞ります
- 世帯数分布（households）は加重平均のウエイトで、世帯の数を推計したものではありません
- 額が NULL の行は、該当する世帯が標本に無いか、額が公表されていない行です。二人以上の世帯の寮・寄宿舎は標本がありません
- 標本調査なので、都市再生機構・公社等借家や寮・寄宿舎のように標本の少ない行はぶれが大きくなります

出典: 総務省統計局 2024年（令和6年）全国家計構造調査。
https://www.e-stat.go.jp/dbview?sid=0004056055

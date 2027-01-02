---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: private_salary.salary_earners_by_industry_and_salary_class_annual
title:
  ja: 業種別・給与階級別の給与所得者数と給与
  en: Salary earners and salaries by industry and salary class
description:
  ja: |-
    民間給与実態統計調査の、1年を通じて勤務した給与所得者の人数と給与を、業種別・給与階級別・男女別に2014年分から持つテーブルです。全国の値です。

    - 合計の行が内訳と同じ列に並ぶので、絞ってから合計してください
    - 業種は国税庁の区分で、日本標準産業分類とは違います
  en: |-
    The number of salary earners who worked the full year and their salaries, from the Statistical Survey of Actual Status for Salary in the Private Sector, by industry, salary class, and sex, from 2014. Values are for the whole country.

    - Total rows are in the same column as the breakdowns, so filter before you sum.
    - Industries follow the classification of the National Tax Agency, which differs from the Japan Standard Industrial Classification.
topics:
  - e-stat
  - 民間給与実態統計調査
  - 国税庁
  - 給与
  - 平均給与
  - 年収
  - 賞与
  - 給与階級
  - 業種
primary_key: [year, industry_code, salary_class_code, sex_code]
sources:
  - id: database-0004009620
    url: https://www.e-stat.go.jp/stat-search/database?statdisp_id=0004009620
columns:
  - name: year
    title:
      ja: 年分
      en: Year of income
    description:
      ja: 年分（西暦4桁）。その年の1月〜12月に支払われた給与。2014〜2024
      en: Tax year (4-digit Western year). Salaries paid from January to December of that year. 2014~2024
  - name: industry_code
    title:
      ja: 業種コード
      en: Industry code
    description:
      ja: 業種コード。1〜14が国税庁の業種区分で、15=合計。日本標準産業分類の大分類とは区切りが違い、10 は学術研究，専門・技術サービス業と教育，学習支援業をまとめた区分、14 は農林水産業と鉱業をまとめた区分
      en: 'Industry code. 1 to 14 are National Tax Agency industry categories and 15=total. The divisions differ from the Japan Standard Industrial Classification major groups: 10 combines scientific research, professional and technical services with education and learning support, and 14 combines agriculture, forestry, fisheries and mining'
  - name: industry
    title:
      ja: 業種
      en: Industry
    description:
      ja: industry_code に対応する業種名
      en: Industry name corresponding to industry_code
  - name: salary_class_code
    title:
      ja: 給与階級コード
      en: Salary class code
    description:
      ja: 給与階級コード。1〜14が給与階級で、15=計。コードが大きいほど給与が高い
      en: Salary class code. 1-14 are salary classes and 15=total. The larger the code, the higher the salary
  - name: salary_class
    title:
      ja: 給与階級
      en: Salary class
    description:
      ja: salary_class_code に対応する名称。「200万円以下」のように上限だけの名前だが、実際は前の階級の上限を超えこの上限以下の区間
      en: Name corresponding to salary_class_code. The name gives only the upper limit, such as "200万円以下" (2 million yen or less), but the class is actually the range above the upper limit of the previous class and up to this upper limit
  - name: salary_class_lower
    title:
      ja: 給与階級の下限
      en: Lower limit of salary class
    description:
      ja: 給与階級の下限（万円）。この値を超える給与が入る。計の行は NULL
      en: Lower limit of the salary class (10,000 yen). Salaries over this value are included. NULL for the total row
  - name: salary_class_upper
    title:
      ja: 給与階級の上限
      en: Upper limit of salary class
    description:
      ja: 給与階級の上限（万円）。この値以下の給与が入る。2,500万円超と計の行は NULL
      en: Upper limit of the salary class (10,000 yen). Salaries at or below this value are included. NULL for the over 25 million yen row and the total row
  - name: sex_code
    title:
      ja: 性別コード
      en: Sex code
    description:
      ja: 性別コード。1=男、2=女、3=計。計と内訳が同じ列にあるので、絞らずに集計すると二重に数える
      en: Sex code. 1=male, 2=female, 3=total. Totals and breakdowns are in the same column, so aggregating without filtering double-counts
  - name: sex
    title:
      ja: 性別
      en: Sex
    description:
      ja: sex_code に対応する名称
      en: Name corresponding to sex_code
  - name: earners
    title:
      ja: 給与所得者数
      en: Number of salary earners
    description:
      ja: 給与所得者数（人）。1年を通じて勤務した給与所得者の推計値。原典で「-」のセルは NULL
      en: Number of salary earners (persons). Estimate of salary earners who worked throughout the year. Cells with "-" in the original are NULL
  - name: average_age
    title:
      ja: 平均年齢
      en: Average age
    description:
      ja: 平均年齢（歳）
      en: Average age (years)
  - name: average_tenure_years
    title:
      ja: 平均勤続年数
      en: Average years of service
    description:
      ja: 平均勤続年数（年）
      en: Average years of service (years)
  - name: wages_total
    title:
      ja: 給料・手当の総額
      en: Total salaries and allowances
    description:
      ja: 給料・手当の総額（百万円）。賞与を含まない
      en: Total salaries and allowances (million yen). Does not include bonuses
  - name: wages_average
    title:
      ja: 給料・手当の平均
      en: Average salaries and allowances
    description:
      ja: 給料・手当の1人あたり平均（千円）
      en: Average salaries and allowances per person (thousand yen)
  - name: bonus_total
    title:
      ja: 賞与の総額
      en: Total bonuses
    description:
      ja: 賞与の総額（百万円）。賞与の支払いが無い区分は NULL
      en: Total bonuses (million yen). NULL for categories with no bonus payments
  - name: bonus_average
    title:
      ja: 賞与の平均
      en: Average bonus
    description:
      ja: 賞与の1人あたり平均（千円）。賞与の支払いが無い区分は NULL
      en: Average bonus per person (thousand yen). NULL for categories with no bonus payments
  - name: pay_total
    title:
      ja: 給与の総額
      en: Total salaries
    description:
      ja: 給与の総額（百万円）。給料・手当と賞与の和で、百万円未満の丸めにより最大1ずれる
      en: Total salaries (million yen). Sum of salaries, allowances and bonuses; may differ by up to 1 because of rounding below one million yen
  - name: pay_average
    title:
      ja: 平均給与
      en: Average salary
    description:
      ja: 給与の1人あたり平均（千円）。給料・手当と賞与の和。国税庁が「平均給与」として公表する値
      en: Average salary per person (thousand yen). Sum of salaries, allowances and bonuses. The value the National Tax Agency publishes as the "average salary"
---
# 民間給与実態統計調査 業種別・給与階級別の給与所得者数と給与

| テーブル | 内容 | 主なカラム |
|---------|------|-----------|
| salary_earners_by_industry_and_salary_class_annual | 1年を通じて勤務した給与所得者の人数・平均年齢・給与。業種別・給与階級別・男女別。全国。2014〜2024年分 | year / industry_code / industry / salary_class_code / salary_class / salary_class_lower / salary_class_upper / sex_code / sex / earners / average_age / average_tenure_years / wages_average / bonus_average / pay_total / pay_average |

国税庁の民間給与実態統計調査のうち、全国計表 第9表（業種別及び給与階級別の給与所得者数・給与額）です。
7,425行（15業種区分 × 15給与階級区分 × 3性別区分 × 11年）で、給与階級別の人数を持つので
平均だけでなく年間給与の分布が見られます。都道府県別の行はありません。

```sql
-- 年間給与が1,000万円を超える人と300万円以下の人の割合（全業種、2014年と2024年）
SELECT year, sex,
    round(100.0 * sum(earners) FILTER (WHERE salary_class_lower >= 1000)
        / max(earners) FILTER (WHERE salary_class_code = '15'), 1) AS over_10m_pct,
    round(100.0 * sum(earners) FILTER (WHERE salary_class_upper <= 300)
        / max(earners) FILTER (WHERE salary_class_code = '15'), 1) AS under_3m_pct
FROM e_stat.private_salary.salary_earners_by_industry_and_salary_class_annual
WHERE industry_code = '15' AND year IN (2014, 2024)
GROUP BY year, sex_code, sex
ORDER BY year, sex_code;
```

2024年分は1,000万円超が6.2%（男9.8%、女1.6%）、300万円以下が31.9%（男17.9%、女50.6%）です。
2014年分はそれぞれ4.5%と40.1%でした。

```sql
-- 業種別の平均給与（2024年分、男女計）
SELECT industry, pay_average, wages_average, bonus_average, earners
FROM e_stat.private_salary.salary_earners_by_industry_and_salary_class_annual
WHERE year = 2024 AND salary_class_code = '15' AND sex_code = '3' AND industry_code <> '15'
ORDER BY pay_average DESC;
```

電気･ガス･熱供給・水道業が8,324千円で最も高く、宿泊業，飲食サービス業の2,793千円が最も低くなります。
全業種の平均給与は4,775千円です。

## 計と内訳が同じ列に並ぶ

業種の合計（industry_code = '15'）、給与階級の計（salary_class_code = '15'）、性別の計（sex_code = '3'）が
内訳と同じ列にあります。足すときはどの軸も計か内訳のどちらかに絞ります。
人数は標本からの推計値なので、内訳の合計と計は最大4人ずれます。

## 給与階級は上限の名前で区間を表す

給与階級の名前は「200万円以下」のように上限だけですが、実際は前の階級の上限を超えこの上限以下の区間です。
salary_class_lower と salary_class_upper に区間の両端を万円で持たせています。
1,000万円までは100万円刻み、その上は1,500万円・2,000万円・2,500万円で区切り、最後が2,500万円超です。

## 業種は国税庁の区分

業種は国税庁の14区分で、日本標準産業分類の大分類とは区切りが違います。学術研究，専門・技術サービス業と
教育，学習支援業が1区分、農林水産業と鉱業が1区分にまとまっています。wage_structure の産業とは
そのまま対応しません。

## 欠けているセル

原典の「-」（該当する計数のないとき）は NULL です。給与所得者のいない66行は全指標が NULL で、
ほかに賞与だけが NULL の行が67行あります。賞与が NULL の行は給与が給料・手当と同じ値です。

## 2013年以前の系列は取らない

e-Stat には2008年からの同名の統計表（0003045946）もありますが、重なる2014〜2021年でも
セルの95%で値が違います。収録はこの表の2014年からの系列だけです。

出典: 国税庁 民間給与実態統計調査。
https://www.e-stat.go.jp/stat-search/database?statdisp_id=0004009620

## 補足: private_salary.salary_earners_by_industry_and_salary_class_annual

民間給与実態統計調査の、1年を通じて勤務した給与所得者の人数と給与を、業種別・給与階級別・男女別に収録する（全国計表 第9表）。
全国の値で、都道府県別の行は無い。
給与階級（salary_class_code）は100万円刻みで1,000万円まで、その上は500万円刻みで2,500万円超まで。
2024年の平均給与（pay_average）は合計で4,775千円。
人数が最も多い給与階級は300万円超400万円以下（16.1%）。
原典で「-」（該当する計数のないとき）のセルは NULL。
この表は2014年からの系列だけを収録する。
https://www.e-stat.go.jp/stat-search/database?statdisp_id=0004009620国税庁ポータル: https://www.nta.go.jp/publication/statistics/kokuzeicho/minkan/toukei.htm

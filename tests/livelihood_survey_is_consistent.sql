{# 国民生活基礎調査 平均所得金額の年次推移 (livelihood_survey.average_income) の検査。
   結果が0行ならテスト成功。

   - 行が1つも無い
   - 所得の年の重複
   - 1985年から最新の年までに抜けがある。2019年の所得は調査をしていない (2020年の調査は中止) ので除く
   - 調査年が最新の所得の年の翌年でない (cat01 と time の読み違い)
   - 平均所得金額・世帯人員1人当たり・等価・有業人員1人当たり稼働所得・平均世帯人員・平均有業人員の
     どれかが NULL の年。表章項目のコードが変わって取れなくなったら落ちる
   - 平均可処分所得金額が1994年以降で NULL。1993年までは大規模調査の年 (1985・1988・1991年) だけにある
   - 1世帯当たり平均所得金額 ÷ 平均世帯人員 が世帯人員1人当たり平均所得金額とずれる。
     平均所得金額は0.1万円、平均世帯人員は0.01人の単位で丸めてあるので、丸めで生じうる幅
     (0.05 + 0.05 ÷ 平均世帯人員 + 平均所得金額 × 0.005 ÷ (平均世帯人員 − 0.005)²) まで許す。2024年の表の実測の最大ずれは
     2018年の0.40万円。可処分所得は金額不詳の世帯を除いた平均なので、この関係は成り立たず検査しない
   - 等価所得が世帯人員1人当たりと1世帯当たりの間に無い #}
WITH t AS (
    SELECT * FROM {{ ref('livelihood_survey_average_income') }}
),

empty AS (
    SELECT 'empty' AS check_name, NULL::INTEGER AS year, NULL::DOUBLE AS difference
    FROM (SELECT COUNT(*) AS n FROM t)
    WHERE n = 0
),

duplicated AS (
    SELECT 'duplicated' AS check_name, year, COUNT(*)::DOUBLE AS difference
    FROM t
    GROUP BY year
    HAVING COUNT(*) > 1
),

missing AS (
    SELECT 'missing' AS check_name, CAST(r.range AS INTEGER) AS year, NULL::DOUBLE AS difference
    FROM range(1985, (SELECT MAX(year) + 1 FROM t)) AS r
    WHERE r.range <> 2019
        AND r.range NOT IN (SELECT year FROM t)
),

survey_year AS (
    SELECT 'survey_year' AS check_name, year, survey_year::DOUBLE AS difference
    FROM t
    WHERE survey_year <> (SELECT MAX(year) + 1 FROM t)
),

null_values AS (
    SELECT 'null_value' AS check_name, year, NULL::DOUBLE AS difference
    FROM t
    WHERE income_per_household IS NULL
        OR income_per_member IS NULL
        OR equivalent_income IS NULL
        OR earned_income_per_earner IS NULL
        OR household_members IS NULL
        OR earners IS NULL
        OR (year >= 1994 AND (
            disposable_income_per_household IS NULL
            OR disposable_income_per_member IS NULL
            OR equivalent_disposable_income IS NULL
        ))
),

per_member AS (
    SELECT
        'per_member' AS check_name,
        year,
        ABS(income_per_household / household_members - income_per_member) AS difference
    FROM t
    WHERE ABS(income_per_household / household_members - income_per_member)
        > 0.05 + 0.05 / household_members
            + income_per_household * 0.005 / POWER(household_members - 0.005, 2)
),

equivalent AS (
    SELECT 'equivalent' AS check_name, year, equivalent_income AS difference
    FROM t
    WHERE equivalent_income NOT BETWEEN income_per_member AND income_per_household
)

SELECT * FROM empty
UNION ALL SELECT * FROM duplicated
UNION ALL SELECT * FROM missing
UNION ALL SELECT * FROM survey_year
UNION ALL SELECT * FROM null_values
UNION ALL SELECT * FROM per_member
UNION ALL SELECT * FROM equivalent

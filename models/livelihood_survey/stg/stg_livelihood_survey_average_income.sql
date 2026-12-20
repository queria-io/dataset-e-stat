{# 所得の年ごとに、表章項目9つを列に並べる。

   cat01 は所得の年（調査年の前年）で、名前は「1985(昭和60)年」の形。time は調査年で、
   名前は「2024年(令和6年)」の形。どちらも先頭の西暦4桁を使う。
   2019年の所得は調査をしていない（2020年の調査は中止）ので全項目が NULL になり、行ごと除く。 #}
WITH base AS (
    SELECT
        CAST(LEFT(cat01_metadata->>'$.name', 4) AS INTEGER) AS year,
        CAST(LEFT(time_metadata->>'$.name', 4) AS INTEGER) AS survey_year,
        cat02,
        value
    FROM {{ ref('raw_livelihood_survey_average_income') }}
),

pivoted AS (
    SELECT
        year,
        survey_year,
        MAX(value) FILTER (WHERE cat02 = '001') AS income_per_household,
        MAX(value) FILTER (WHERE cat02 = '002') AS income_per_member,
        MAX(value) FILTER (WHERE cat02 = '003') AS equivalent_income,
        MAX(value) FILTER (WHERE cat02 = '004') AS disposable_income_per_household,
        MAX(value) FILTER (WHERE cat02 = '005') AS disposable_income_per_member,
        MAX(value) FILTER (WHERE cat02 = '006') AS equivalent_disposable_income,
        MAX(value) FILTER (WHERE cat02 = '007') AS earned_income_per_earner,
        MAX(value) FILTER (WHERE cat02 = '008') AS household_members,
        MAX(value) FILTER (WHERE cat02 = '009') AS earners
    FROM base
    GROUP BY year, survey_year
)

SELECT *
FROM pivoted
WHERE COALESCE(
    income_per_household, income_per_member, equivalent_income,
    disposable_income_per_household, disposable_income_per_member, equivalent_disposable_income,
    earned_income_per_earner, household_members, earners
) IS NOT NULL

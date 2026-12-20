SELECT
    year,
    survey_year,
    income_per_household,
    income_per_member,
    equivalent_income,
    disposable_income_per_household,
    disposable_income_per_member,
    equivalent_disposable_income,
    earned_income_per_earner,
    household_members,
    earners
FROM {{ ref('stg_livelihood_survey_average_income') }}

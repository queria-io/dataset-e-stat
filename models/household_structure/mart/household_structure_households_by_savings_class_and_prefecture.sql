SELECT
    area AS area_code,
    area_name,
    area_level,
    year,
    household_type_code,
    household_type,
    savings_class_code,
    savings_class,
    savings_lower,
    savings_upper,
    sample_households,
    households,
    savings_per_household_yen,
    liabilities_per_household_yen,
    assets_per_household_yen,
    income_per_household_yen
FROM {{ ref('stg_household_structure_savings_class') }}
ORDER BY area_code, household_type_code, savings_class_code

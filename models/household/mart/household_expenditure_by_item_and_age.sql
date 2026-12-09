SELECT
    cat01 AS item_code,
    item_name,
    item_level,
    item_parent,
    cat02,
    household_type,
    age_class_code,
    age_class,
    age_lower,
    age_upper,
    area AS area_code,
    area_name,
    time,
    time_name,
    year,
    unit,
    value
FROM {{ ref('stg_household_expenditure_age') }}

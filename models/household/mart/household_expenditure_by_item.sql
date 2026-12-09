SELECT
    cat01 AS item_code,
    item_name,
    item_level,
    item_parent,
    cat02,
    household_type,
    area AS area_code,
    area_name,
    time,
    time_name,
    frequency,
    year,
    month,
    unit,
    value
FROM {{ ref('stg_household_expenditure') }}

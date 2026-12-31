SELECT
    area AS area_code,
    area_name,
    area_level,
    year,
    household_type_code,
    household_type,
    item_code,
    item_name,
    item_level,
    item_parent,
    expenditure_yen,
    sample_households,
    households,
    household_members,
    members_under_18,
    members_65_and_over,
    earners,
    head_age
FROM {{ ref('stg_household_structure_item') }}
ORDER BY area_code, household_type_code, item_code

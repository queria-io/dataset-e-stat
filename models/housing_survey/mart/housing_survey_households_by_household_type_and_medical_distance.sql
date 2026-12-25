SELECT
    area AS area_code,
    area_name,
    area_level,
    parent_area,
    household_type_code,
    household_type,
    distance_code,
    distance,
    households
FROM {{ ref('stg_housing_survey_medical_distance') }}

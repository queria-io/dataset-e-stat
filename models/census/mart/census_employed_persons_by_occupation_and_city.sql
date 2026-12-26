SELECT
    area_code,
    area_name,
    area_level,
    parent_area,
    sex_code,
    sex,
    occupation_code,
    occupation,
    age_class_code,
    age_class,
    employed_persons,
    source_url
FROM {{ ref('stg_census_occupation_age') }}

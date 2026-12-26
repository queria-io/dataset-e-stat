SELECT
    area_code,
    area_name,
    area_level,
    parent_area,
    sex_code,
    sex,
    age_class_code,
    age_class,
    location_code,
    location,
    population,
    employed_persons,
    students,
    source_url
FROM {{ ref('stg_census_daytime_age') }}

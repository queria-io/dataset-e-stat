SELECT
    area_code,
    area_name,
    area_level,
    parent_area,
    sex_code,
    sex,
    age_class_code,
    age_class,
    industry_code,
    industry,
    employed_persons,
    source_url
FROM {{ ref('stg_census_workplace_industry') }}

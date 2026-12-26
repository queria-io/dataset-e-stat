SELECT
    area_code,
    city_code,
    city_name,
    town_name,
    area_level,
    industry_code,
    industry_name,
    organization_code,
    organization,
    establishments,
    employees,
    male_employees,
    female_employees,
    source_url
FROM {{ ref('stg_economic_census_small_area_industry') }}

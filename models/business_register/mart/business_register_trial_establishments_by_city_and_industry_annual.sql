SELECT
    year,
    area_code,
    area_name,
    area_level,
    parent_area,
    industry_code,
    industry_name,
    industry_level,
    parent_industry,
    organization_code,
    organization,
    establishments,
    employees,
    regular_employees,
    source_url
FROM {{ ref('stg_business_register_establishment') }}

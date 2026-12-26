SELECT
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
    is_reprint,
    establishments,
    employees,
    sales_million_yen,
    source_url
FROM {{ ref('stg_economic_census_2024_industry') }}

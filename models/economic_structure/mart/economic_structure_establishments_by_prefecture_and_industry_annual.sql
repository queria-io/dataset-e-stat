SELECT
    year,
    area AS area_code,
    area_name,
    area_level,
    industry_code,
    industry_name,
    industry_level,
    establishments,
    sales_million_yen
FROM {{ ref('stg_economic_structure_establishment') }}

SELECT
    industry_code,
    industry_name,
    industry_level,
    parent_industry_code,
    time,
    month_start,
    is_preliminary,
    sales_million_yen
FROM {{ ref('stg_service_industry_sales_monthly') }}
ORDER BY month_start, industry_code

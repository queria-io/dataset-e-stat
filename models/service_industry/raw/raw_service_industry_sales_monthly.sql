SELECT tab, cat01, cat01_metadata, area, time, unit, value
FROM {{ source('estat_source', 'service_industry_sales_monthly') }}

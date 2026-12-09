SELECT
    prefecture_code,
    area AS area_code,
    area_name,
    region_code,
    region_name,
    time,
    time_name,
    year,
    month,
    output
FROM {{ ref('stg_construction_prefecture_monthly') }}

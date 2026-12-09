SELECT
    cat02,
    item_name,
    item_note,
    area AS area_code,
    area_name,
    area_note,
    time,
    time_name,
    year,
    unit,
    value
FROM {{ ref('stg_retail_price_annual') }}

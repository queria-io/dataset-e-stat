SELECT
    tab,
    tab_name,
    cat01 AS item_code,
    item_name,
    area AS area_code,
    area_name,
    time,
    time_name,
    year,
    unit,
    value
FROM {{ ref('stg_cpi_2025') }}

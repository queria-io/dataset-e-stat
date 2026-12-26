SELECT
    year,
    category,
    item,
    parent_item,
    is_subtotal,
    subset,
    area_code,
    area_name,
    prefecture_code,
    production,
    unit,
    symbol,
    source_sha256
FROM {{ ref('stg_forestry_special_product') }}
ORDER BY category, item, subset NULLS FIRST, area_code, year

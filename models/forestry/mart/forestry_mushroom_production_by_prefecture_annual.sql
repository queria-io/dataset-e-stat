SELECT
    year,
    item,
    parent_item,
    is_subtotal,
    area_code,
    area_name,
    prefecture_code,
    production_t,
    dry_weight_t,
    symbol,
    source_sha256
FROM {{ ref('stg_forestry_mushroom') }}
ORDER BY item, area_code, year

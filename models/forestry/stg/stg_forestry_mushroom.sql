SELECT
    year,
    item,
    parent_item,
    is_subtotal,
    area AS area_code,
    area_name,
    CASE WHEN area <> '00000' THEN left(area, 2) END AS prefecture_code,
    production_t,
    dry_weight_t,
    symbol,
    source_sha256
FROM {{ ref('raw_forestry_mushroom') }}

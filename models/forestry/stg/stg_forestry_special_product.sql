SELECT
    year,
    category,
    item,
    parent_item,
    is_subtotal,
    subset,
    area AS area_code,
    area_name,
    CASE WHEN area <> '00000' THEN left(area, 2) END AS prefecture_code,
    production,
    unit,
    symbol,
    source_sha256
FROM {{ ref('raw_forestry_special_product') }}

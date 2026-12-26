SELECT
    sector,
    year,
    species,
    parent_species,
    is_subtotal,
    area AS area_code,
    area_name,
    CASE WHEN area <> '00000' THEN left(area, 2) END AS prefecture_code,
    quantity_t AS production_t,
    symbol,
    source_sha256
FROM {{ ref('raw_fishery_production') }}

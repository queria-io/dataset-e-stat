SELECT
    sector,
    year,
    species,
    parent_species,
    is_subtotal,
    area_code,
    area_name,
    prefecture_code,
    production_t,
    symbol,
    source_sha256
FROM {{ ref('stg_fishery_production') }}
ORDER BY sector, species, area_code, year

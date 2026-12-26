SELECT
    year,
    species,
    parent_species,
    is_subtotal,
    area_code,
    area_name,
    prefecture_code,
    production_m3,
    sawnwood_m3,
    plywood_m3,
    wood_chips_m3,
    production_m3_symbol,
    sawnwood_m3_symbol,
    plywood_m3_symbol,
    wood_chips_m3_symbol,
    source_sha256
FROM {{ ref('stg_forestry_roundwood') }}
ORDER BY species, area_code, year

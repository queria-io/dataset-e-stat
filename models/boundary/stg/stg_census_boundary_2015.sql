SELECT
    key_code,
    prefecture_code,
    prefecture,
    city_code,
    city_and_county,
    area_name,
    hcode,
    duplicate_symbol,
    enclave_symbol,
    island_symbol,
    population::BIGINT AS population,
    households::BIGINT AS households,
    -- WKB は座標系を持たない。原典の GML と同じ EPSG:4612 を付ける
    ST_SetCRS(ST_GeomFromWKB(geometry_wkb), 'EPSG:4612') AS geometry
FROM {{ ref('raw_census_boundary_2015') }}

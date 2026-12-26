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
    ST_GeomFromWKB(geometry_wkb) AS geometry
FROM {{ ref('raw_census_boundary_2015') }}

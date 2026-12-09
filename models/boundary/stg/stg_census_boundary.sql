SELECT
    KEY_CODE AS key_code,
    PREF AS prefecture_code,
    PREF_NAME AS prefecture,
    CITY AS city_code,
    CITY_NAME AS city_and_county,
    S_NAME AS area_name,
    HCODE AS hcode,
    KIGO_E AS duplicate_symbol,
    KIGO_D AS enclave_symbol,
    KIGO_I AS island_symbol,
    AREA_MAX_F AS area_max_f,
    JINKO AS population,
    SETAI AS households,
    X_CODE AS centroid_longitude,
    Y_CODE AS centroid_latitude,
    AREA AS area_m2,
    geom AS geometry
FROM {{ ref('raw_census_boundary') }}
WHERE geom IS NOT NULL

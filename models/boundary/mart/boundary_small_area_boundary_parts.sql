SELECT
    key_code,
    prefecture_code,
    prefecture,
    city_code,
    city_and_county,
    area_name,
    duplicate_symbol,
    enclave_symbol,
    island_symbol,
    geometry
FROM {{ ref('stg_census_boundary') }}
-- 水面調査区と町丁・字等のコードが割り当てられていない図形を除く。
WHERE hcode = 8101
  AND LENGTH(key_code) IN (9, 11)
ORDER BY key_code, duplicate_symbol

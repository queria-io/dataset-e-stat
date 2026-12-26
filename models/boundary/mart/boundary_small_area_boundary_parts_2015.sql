{{ config(
    pre_hook="CALL {{ this.database }}.set_option('parquet_row_group_size', 4096, schema => '{{ this.schema }}')"
) }}

WITH parts AS (
    SELECT
        key_code,
        prefecture_code,
        prefecture,
        prefecture_code || city_code AS city_code,
        city_and_county,
        area_name,
        duplicate_symbol,
        enclave_symbol,
        island_symbol,
        population,
        households,
        geometry
    FROM {{ ref('stg_census_boundary_2015') }}
    -- 水面調査区と町丁・字等のコードが割り当てられていない図形を除く。
    WHERE hcode = 8101
      AND LENGTH(key_code) IN (9, 11)
)

SELECT
    key_code,
    prefecture_code,
    prefecture,
    city_code,
    {{ local_government_code('city_code') }} AS local_government_code,
    city_and_county,
    area_name,
    duplicate_symbol,
    enclave_symbol,
    island_symbol,
    population,
    households,
    geometry
FROM parts
ORDER BY key_code, duplicate_symbol

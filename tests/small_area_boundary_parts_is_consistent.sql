WITH parts AS (
    SELECT * FROM {{ ref('boundary_small_area_boundary_parts') }}
),
representatives AS (
    SELECT key_code
    FROM parts
    WHERE duplicate_symbol IS NULL OR duplicate_symbol = 'E1'
),
source_representatives AS (
    SELECT key_code
    FROM {{ ref('stg_census_boundary') }}
    WHERE hcode = 8101
      AND LENGTH(key_code) IN (9, 11)
      AND (duplicate_symbol IS NULL OR duplicate_symbol = 'E1')
),
missing_representatives AS (
    FROM source_representatives
    EXCEPT ALL
    FROM representatives
),
extra_representatives AS (
    FROM representatives
    EXCEPT ALL
    FROM source_representatives
),
expected_cities(city_code, local_government_code, city_and_county) AS (
    VALUES
        ('01101', '011011', '札幌市中央区'),
        ('04101', '041017', '仙台市青葉区'),
        ('04202', '042021', '石巻市'),
        ('36202', '362026', '鳴門市'),
        ('40202', '402028', '大牟田市')
),
missing_cities AS (
    FROM expected_cities
    EXCEPT
    SELECT city_code, local_government_code, city_and_county FROM parts
)
SELECT 'duplicate_part' AS issue, key_code
FROM parts
GROUP BY key_code, COALESCE(duplicate_symbol, '')
HAVING COUNT(*) > 1
UNION ALL
SELECT 'invalid_representative_count', key_code
FROM parts
GROUP BY key_code
HAVING COUNT(*) FILTER (WHERE duplicate_symbol IS NULL OR duplicate_symbol = 'E1') <> 1
UNION ALL
SELECT 'invalid_part', key_code
FROM parts
WHERE NOT COALESCE(
    REGEXP_FULL_MATCH(key_code, '[0-9]{9}([0-9]{2})?')
    AND REGEXP_FULL_MATCH(prefecture_code, '0[1-9]|[1-3][0-9]|4[0-7]')
    AND prefecture_code = LEFT(key_code, 2)
    AND city_code = LEFT(key_code, 5)
    AND local_government_code = {{ local_government_code('city_code') }},
    false
)
   OR geometry IS NULL
   OR enclave_symbol = 'D1'
UNION ALL
SELECT 'missing_prefecture', NULL
FROM parts
HAVING COUNT(DISTINCT prefecture_code) <> 47
UNION ALL
SELECT 'missing_representative', key_code FROM missing_representatives
UNION ALL
SELECT 'extra_representative', key_code FROM extra_representatives
UNION ALL
SELECT 'missing_city_example', city_code FROM missing_cities

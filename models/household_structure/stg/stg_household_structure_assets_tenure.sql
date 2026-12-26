{# 1世帯当たりの資産・負債の額を、世帯の種類 × 現住居の所有関係 × 資産・負債の種類で1行に並べる。

   集計世帯数と世帯数分布は、資産・負債の種類が 0 総数の行にだけ載るので、同じ世帯の全部の行に付ける。
   額は千円単位で公表されているので円に直す。額が載るのは表章項目 04 で、割合 (5・6 で始まる種類) は 05 にだけ載る。 #}
WITH base AS (
    SELECT
        CAST(LEFT(time, 4) AS INTEGER) AS year,
        cat01 AS household_type_code,
        cat01_metadata->>'$.name' AS household_type,
        cat05 AS tenure_code,
        cat05_metadata->>'$.name' AS tenure,
        cat04 AS asset_type_code,
        cat04_metadata->>'$.name' AS asset_type,
        LEFT(tab, 2) AS item,
        TRY_CAST(value AS DOUBLE) AS value
    FROM {{ ref('raw_household_structure_assets_tenure') }}
    WHERE cat02 = '0'
        AND cat03 = '0'
        AND area = '00000'
),

weights AS (
    SELECT
        year,
        household_type_code,
        tenure_code,
        MAX(value) FILTER (WHERE item = '06') AS sample_households,
        MAX(value) FILTER (WHERE item = '07') AS households
    FROM base
    WHERE asset_type_code = '0'
    GROUP BY ALL
)

SELECT
    b.year,
    b.household_type_code,
    b.household_type,
    b.tenure_code,
    b.tenure,
    b.asset_type_code,
    b.asset_type,
    w.sample_households,
    w.households,
    1000 * b.value AS amount_per_household_yen
FROM base AS b
INNER JOIN weights AS w USING (year, household_type_code, tenure_code)
WHERE b.item = '04'
    AND regexp_matches(b.asset_type_code, '^[234]')

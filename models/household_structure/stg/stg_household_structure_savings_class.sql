{# 貯蓄現在高階級別の世帯数分布と1世帯当たりの額を、地域 × 世帯の種類 × 階級で1行に並べる。

   地域は全国 (00000) と都道府県 (01000〜47000)。原典の都市階級・地方・大都市圏の行は取らない。
   集計世帯数は 00 平均の行にだけ載る。額は千円単位で公表されているので円に直す。
   階級の幅 (万円) は 01〜19 の区分の名前から取る。 #}
WITH base AS (
    SELECT
        area,
        area_metadata->>'$.name' AS area_name,
        CAST(LEFT(time, 4) AS INTEGER) AS year,
        cat01 AS household_type_code,
        cat01_metadata->>'$.name' AS household_type,
        cat04 AS savings_class_code,
        cat04_metadata->>'$.name' AS savings_class,
        LEFT(tab, 2) AS item,
        TRY_CAST(value AS DOUBLE) AS value
    FROM {{ ref('raw_household_structure_savings_class') }}
    WHERE cat02 = '0'
        AND cat03 = '0'
        AND (area = '00000' OR (RIGHT(area, 3) = '000' AND LEFT(area, 2) BETWEEN '01' AND '47'))
)

SELECT
    area,
    area_name,
    CASE WHEN area = '00000' THEN 'national' ELSE 'prefecture' END AS area_level,
    year,
    household_type_code,
    household_type,
    savings_class_code,
    savings_class,
    CASE
        WHEN savings_class_code = '00' THEN NULL
        WHEN savings_class LIKE '%未満' THEN 0
        ELSE TRY_CAST(regexp_extract(savings_class, '^(\d+)', 1) AS INTEGER)
    END AS savings_lower,
    CASE
        WHEN savings_class LIKE '%未満' THEN TRY_CAST(regexp_extract(savings_class, '^(\d+)', 1) AS INTEGER)
        ELSE TRY_CAST(regexp_extract(savings_class, '(\d+)万円$', 1) AS INTEGER)
    END AS savings_upper,
    MAX(value) FILTER (WHERE item = '06') AS sample_households,
    MAX(value) FILTER (WHERE item = '07') AS households,
    1000 * MAX(value) FILTER (WHERE item = '17') AS savings_per_household_yen,
    1000 * MAX(value) FILTER (WHERE item = '75') AS liabilities_per_household_yen,
    1000 * MAX(value) FILTER (WHERE item = '74') AS assets_per_household_yen,
    1000 * MAX(value) FILTER (WHERE item = '03') AS income_per_household_yen
FROM base
GROUP BY ALL

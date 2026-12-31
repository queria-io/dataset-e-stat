{# 消費支出とその内訳を 地域 × 世帯の種類 × 収支項目 で1行にし、同じ地域・世帯の種類の付帯値を列に並べる。

   全世帯では、収入・非消費支出などの項目に値が無い (勤労者世帯・無職世帯だけで集計される) ので、
   消費支出 (2101) と、コードが 2101 で始まる内訳だけを使う。
   付帯値は収支項目の 0 総数 (集計世帯数・世帯数分布) と 1 平均 (世帯人員など) の行にだけ載る。 #}
WITH base AS (
    SELECT *
    FROM {{ ref('raw_household_structure_item') }}
    WHERE cat02 = '0'
        AND cat03 = '0'
        AND (area = '00000' OR (RIGHT(area, 3) = '000' AND LEFT(area, 2) BETWEEN '01' AND '47'))
),

expenditure AS (
    SELECT
        area,
        area_metadata->>'$.name' AS area_name,
        time,
        cat01 AS household_type_code,
        cat01_metadata->>'$.name' AS household_type,
        cat04 AS item_code,
        cat04_metadata->>'$.name' AS item_name,
        CAST(cat04_metadata->>'$.level' AS INTEGER) AS item_level,
        CASE WHEN cat04 <> '2101' THEN cat04_metadata->>'$.parent_code' END AS item_parent,
        value AS expenditure_yen
    FROM base
    WHERE LEFT(tab, 2) = '01'
        AND cat04 LIKE '2101%'
),

attributes AS (
    SELECT
        area,
        time,
        cat01 AS household_type_code,
        MAX(value) FILTER (WHERE LEFT(tab, 2) = '06' AND cat04 = '0') AS sample_households,
        MAX(value) FILTER (WHERE LEFT(tab, 2) = '07' AND cat04 = '0') AS households,
        MAX(value) FILTER (WHERE LEFT(tab, 2) = '08' AND cat04 = '1') AS household_members,
        MAX(value) FILTER (WHERE LEFT(tab, 2) = '09' AND cat04 = '1') AS members_under_18,
        MAX(value) FILTER (WHERE LEFT(tab, 2) = '10' AND cat04 = '1') AS members_65_and_over,
        MAX(value) FILTER (WHERE LEFT(tab, 2) = '11' AND cat04 = '1') AS earners,
        MAX(value) FILTER (WHERE LEFT(tab, 2) = '12' AND cat04 = '1') AS head_age
    FROM base
    GROUP BY area, time, cat01
)

SELECT
    e.area,
    e.area_name,
    CASE WHEN e.area = '00000' THEN 'national' ELSE 'prefecture' END AS area_level,
    CAST(LEFT(e.time, 4) AS INTEGER) AS year,
    e.household_type_code,
    e.household_type,
    e.item_code,
    e.item_name,
    e.item_level,
    e.item_parent,
    e.expenditure_yen,
    a.sample_households,
    a.households,
    a.household_members,
    a.members_under_18,
    a.members_65_and_over,
    a.earners,
    a.head_age
FROM expenditure AS e
LEFT JOIN attributes AS a
    ON e.area = a.area AND e.time = a.time AND e.household_type_code = a.household_type_code

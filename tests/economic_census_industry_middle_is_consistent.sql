-- 経済センサス 産業中分類別の表 (establishments_by_industry_middle_and_city) の整合を検証する。結果が0行ならテスト成功。
--
-- 1. 地域の段ごとの数が establishments_by_industry_and_city と同じ (全国1・都道府県47・市町村と特別区部1,719・
--    区199) で、地域 × 産業が1行ずつ (130区分) そろっている。area_level が付かない地域も見る
-- 2. 全国の全産業が原典の値 (事業所数 5,156,063・従業者数 57,949,915) に一致する。表章項目の
--    コードが振り直されると mart の列が丸ごと 0 になるので、値そのもので見る
-- 3. 都道府県の和と、市町村・特別区部の和が全国に一致する (全産業)
-- 4. 全産業 = 農林漁業 + 非農林漁業、非農林漁業 = 大分類の和、大分類 = 内訳 (G1 など) の和が
--    全行で一致する。中分類の和と、農林漁業の内訳 (A・B) の和は親を超えない (原典で親より
--    小さい区分がある)

WITH m AS (
    SELECT * FROM {{ ref('economic_census_establishments_by_industry_middle_and_city') }}
),

level_counts AS (
    SELECT
        'area_level ' || COALESCE(l.area_level, 'NULL') AS check_name,
        COUNT(DISTINCT m.area_code) AS actual,
        l.expected
    FROM (VALUES ('national', 1), ('prefecture', 47), ('municipality', 1719), ('ward', 199))
        AS l (area_level, expected)
    LEFT JOIN m USING (area_level)
    GROUP BY ALL
    HAVING COUNT(DISTINCT m.area_code) <> l.expected
    UNION ALL
    SELECT 'area_level NULL', COUNT(*), 0
    FROM m
    WHERE area_level IS NULL
    HAVING COUNT(*) > 0
),

cells AS (
    SELECT 'cells ' || area_code AS check_name, COUNT(*) AS actual, 130 AS expected
    FROM m
    GROUP BY area_code
    HAVING COUNT(*) <> 130 OR COUNT(DISTINCT industry_code) <> 130
),

national AS (
    SELECT 'national ' || x.name AS check_name, x.actual, x.expected
    FROM (
        SELECT 'establishments' AS name, MAX(establishments) AS actual, 5156063 AS expected
        FROM m WHERE area_code = '00000' AND industry_code = 'AR'
        UNION ALL
        SELECT 'employees', MAX(employees), 57949915
        FROM m WHERE area_code = '00000' AND industry_code = 'AR'
    ) AS x
    WHERE x.actual IS DISTINCT FROM x.expected
),

area_totals AS (
    SELECT 'area_level sum ' || s.area_level AS check_name, s.establishments AS actual, n.establishments AS expected
    FROM (
        SELECT area_level, SUM(establishments) AS establishments, SUM(employees) AS employees
        FROM m
        WHERE industry_code = 'AR' AND area_level IN ('prefecture', 'municipality')
        GROUP BY area_level
    ) AS s
    CROSS JOIN (SELECT establishments, employees FROM m WHERE area_code = '00000' AND industry_code = 'AR') AS n
    WHERE s.establishments <> n.establishments OR s.employees <> n.employees
),

children AS (
    SELECT
        c.area_code,
        c.parent_industry,
        SUM(c.establishments) AS establishments,
        SUM(c.employees) AS employees,
        -- 中分類 (4) と農林漁業の内訳 (A・B) は親を超えないことだけを見る
        BOOL_OR(c.industry_level = 4 OR c.parent_industry = 'AB') AS upper_bound_only
    FROM m AS c
    WHERE c.parent_industry IS NOT NULL
    GROUP BY c.area_code, c.parent_industry
    UNION ALL
    SELECT area_code, 'AR', SUM(establishments), SUM(employees), FALSE
    FROM m
    WHERE industry_code IN ('AB', 'CR')
    GROUP BY area_code
),

hierarchy AS (
    SELECT
        'hierarchy ' || p.area_code || ' ' || p.industry_code AS check_name,
        c.establishments AS actual,
        p.establishments AS expected
    FROM children AS c
    JOIN m AS p ON p.area_code = c.area_code AND p.industry_code = c.parent_industry
    WHERE CASE
        WHEN c.upper_bound_only
            THEN c.establishments > p.establishments OR c.employees > p.employees
        ELSE c.establishments <> p.establishments OR c.employees <> p.employees
    END
)

SELECT * FROM level_counts
UNION ALL SELECT * FROM cells
UNION ALL SELECT * FROM national
UNION ALL SELECT * FROM area_totals
UNION ALL SELECT * FROM hierarchy

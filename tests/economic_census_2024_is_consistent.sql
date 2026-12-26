-- 令和6年経済センサス‐基礎調査 参考表の表 (establishments_by_industry_and_city_2024) の整合を検証する。
-- 結果が0行ならテスト成功。
--
-- 1. 地域の段ごとの数が 全国1・都道府県47・市町村と特別区部1,719・区195 で、地域 × 27 産業 × 6 経営組織が1行ずつある
-- 2. 全国の全産業が原典の値 (事業所数 4,758,114・従業者数 56,518,536) に一致する
-- 3. 親の地域の値が、親を同じくする地域の和に一致する。市町村と特別区部の和が全国に一致する
-- 4. 全産業 = 農林漁業 + 大分類の和、総数 = 個人 + 会社 + 会社以外の法人
--
-- 元表は手元でだけ取り込む (load_local.py economic_census_2024)。元表が無いカタログでは検査しない。

{% if local_source_loaded('economic_census_2024_industry') %}
WITH t AS (
    SELECT * FROM {{ ref('economic_census_establishments_by_industry_and_city_2024') }}
),

areas AS (
    SELECT 'areas' AS check_name,
        concat_ws(',',
            count(DISTINCT area_code) FILTER (WHERE area_level = 'national'),
            count(DISTINCT area_code) FILTER (WHERE area_level = 'prefecture'),
            count(DISTINCT area_code) FILTER (WHERE area_level = 'municipality'),
            count(DISTINCT area_code) FILTER (WHERE area_level = 'ward'),
            count(*), count(DISTINCT (area_code, industry_code, organization_code)),
            count(*) FILTER (WHERE area_level IS NULL OR (parent_area IS NULL AND area_level <> 'national'))) AS actual,
        '1,47,1719,195,317844,317844,0' AS expected
    FROM t
),

national AS (
    SELECT 'national' AS check_name, concat_ws(',', establishments, employees) AS actual, '4758114,56518536' AS expected
    FROM t
    WHERE area_code = '00000' AND industry_code = 'AR' AND organization_code = '0'
),

parents AS (
    SELECT 'area ' || p.area_code || ' ' || p.industry_code || ' ' || p.organization_code AS check_name,
        concat_ws(',', c.establishments, c.employees) AS actual, concat_ws(',', p.establishments, p.employees) AS expected
    FROM t AS p
    JOIN (
        SELECT parent_area, industry_code, organization_code, sum(establishments) AS establishments, sum(employees) AS employees
        FROM t GROUP BY ALL
    ) AS c ON c.parent_area = p.area_code AND c.industry_code = p.industry_code AND c.organization_code = p.organization_code
),

municipalities AS (
    SELECT 'municipalities ' || industry_code || ' ' || organization_code AS check_name,
        sum(employees) FILTER (WHERE area_level = 'municipality')::VARCHAR AS actual,
        max(employees) FILTER (WHERE area_level = 'national')::VARCHAR AS expected
    FROM t GROUP BY industry_code, organization_code
),

industries AS (
    SELECT 'industry ' || area_code || ' ' || organization_code AS check_name,
        sum(employees) FILTER (WHERE industry_code = 'AB' OR industry_level = 2)::VARCHAR AS actual,
        max(employees) FILTER (WHERE industry_code = 'AR')::VARCHAR AS expected
    FROM t GROUP BY area_code, organization_code
),

organizations AS (
    SELECT 'organization ' || area_code || ' ' || industry_code AS check_name,
        sum(employees) FILTER (WHERE organization_code IN ('1', '2', '3'))::VARCHAR AS actual,
        max(employees) FILTER (WHERE organization_code = '0')::VARCHAR AS expected
    FROM t GROUP BY area_code, industry_code
)

SELECT * FROM (
    SELECT * FROM areas
    UNION ALL SELECT * FROM national
    UNION ALL SELECT * FROM parents
    UNION ALL SELECT * FROM municipalities
    UNION ALL SELECT * FROM industries
    UNION ALL SELECT * FROM organizations
)
WHERE actual IS DISTINCT FROM expected
{% else %}
SELECT NULL::VARCHAR AS check_name, NULL::VARCHAR AS actual, NULL::VARCHAR AS expected
WHERE FALSE
{% endif %}

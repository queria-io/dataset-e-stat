-- fishery.production_by_prefecture_annual が、原典の構造どおりに読めていることを検証する。結果が0行ならテスト成功。
--
-- 1. どの部門も、最初の年（海面漁業は1956年、ほかは2003年）から最新の年まで抜けが無い
-- 2. 2003年からは毎年、海面は全国と39都道府県、内水面は全国と47都道府県がそろう
-- 3. 部門・年・魚種・地域の行は 1 つだけ
-- 4. 2007年からは、合計がすぐ下のまとまりの和に一致する（列の読み違いを捕まえる）。原典は t 単位に
--    丸めるので 5t まで許す。秘匿 (x) のある行は比べない
-- 5. 2003年からは、都道府県の合計を足すと全国になる（行の読み違いを捕まえる）。許す差は 4 と同じ
-- 6. 値の無い行だけに symbol がある

WITH v AS (
    SELECT * FROM {{ ref('fishery_production_by_prefecture_annual') }}
),

span AS (
    SELECT sector, min(year) AS first_year, count(DISTINCT year) AS n, max(year) - min(year) + 1 AS expected
    FROM v GROUP BY ALL
),

areas AS (
    SELECT sector, year, count(DISTINCT area_code) AS n FROM v WHERE year >= 2003 GROUP BY ALL
),

parts AS (
    SELECT sector, year, area_code,
        max(production_t) FILTER (WHERE species = '合計') AS total,
        sum(production_t) FILTER (WHERE parent_species = '合計') AS part_sum,
        count(*) FILTER (WHERE symbol IN ('x', '…') AND (species = '合計' OR parent_species = '合計')) AS hidden
    FROM v WHERE year >= 2007 GROUP BY ALL
),

nationwide AS (
    SELECT sector, year,
        max(production_t) FILTER (WHERE area_code = '00000') AS total,
        sum(production_t) FILTER (WHERE area_code <> '00000') AS prefecture_sum,
        count(*) FILTER (WHERE symbol IN ('x', '…')) AS hidden
    FROM v WHERE species = '合計' AND year >= 2003 GROUP BY ALL
)

SELECT 'span ' || sector AS check_name, n || ' from ' || first_year AS actual, expected::VARCHAR AS expected
FROM span WHERE n <> expected OR first_year <> CASE sector WHEN '海面漁業' THEN 1956 ELSE 2003 END

UNION ALL
SELECT 'sectors', count(*)::VARCHAR, '4' FROM span HAVING count(*) <> 4

UNION ALL
SELECT 'areas ' || sector || ' ' || year, n::VARCHAR, CASE WHEN sector LIKE '海面%' THEN '40' ELSE '48' END
FROM areas WHERE n <> CASE WHEN sector LIKE '海面%' THEN 40 ELSE 48 END

UNION ALL
SELECT 'duplicate ' || sector || ' ' || year || ' ' || species || ' ' || area_code, count(*)::VARCHAR, '1'
FROM v GROUP BY sector, year, species, area_code HAVING count(*) > 1

UNION ALL
SELECT 'parts ' || sector || ' ' || year || ' ' || area_code, part_sum::VARCHAR, total::VARCHAR
FROM parts WHERE hidden = 0 AND abs(coalesce(part_sum, 0) - coalesce(total, 0)) > 5

UNION ALL
SELECT 'nationwide ' || sector || ' ' || year, prefecture_sum::VARCHAR, total::VARCHAR
FROM nationwide WHERE hidden = 0 AND NOT coalesce(abs(prefecture_sum - total) <= 5, false)

UNION ALL
SELECT 'symbol ' || sector || ' ' || year || ' ' || species || ' ' || area_code, production_t::VARCHAR, symbol
FROM v WHERE (production_t IS NULL) <> (symbol IS NOT NULL)

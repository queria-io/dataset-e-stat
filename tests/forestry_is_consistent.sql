-- forestry の 2 テーブルが、原典の構造どおりに読めていることを検証する。結果が0行ならテスト成功。
--
-- 1. 丸太は2003年、きのこは2005年から最新の年まで抜けが無く、毎年、全国と47都道府県がそろう
-- 2. 丸太は毎年9樹種。年・樹種（品目）・地域の行は 1 つだけ
-- 3. 丸太の全国は、用途別の和と、都道府県の和に一致する。原典は千立方メートル単位に丸めるので、
--    用途別は 3,000、都道府県は 47都道府県の丸めの分として 25,000 まで許す
-- 4. きのこの合計は、秘匿 (x) の無い行で、品目の和に一致する。2009年までは原典の合計が内訳と最大で
--    115t ずれるので、2010年から見る
-- 5. 乾しいたけは乾燥した重さの7倍、乾きくらげ類は10倍で生に換算した値が入る。公表の丸めで 1t まで許す

WITH w AS (
    SELECT * FROM {{ ref('forestry_roundwood_production_by_prefecture_annual') }}
),

m AS (
    SELECT * FROM {{ ref('forestry_mushroom_production_by_prefecture_annual') }}
),

rows_by_year AS (
    SELECT 'roundwood' AS name, year, area_code, species AS item FROM w
    UNION ALL
    SELECT 'mushroom', year, area_code, item FROM m
),

span AS (
    SELECT name, min(year) AS first_year, count(DISTINCT year) AS n, max(year) - min(year) + 1 AS expected
    FROM rows_by_year GROUP BY ALL
),

prefecture_sum AS (
    SELECT year, species,
        max(production_m3) FILTER (WHERE area_code = '00000') AS total,
        sum(production_m3) FILTER (WHERE area_code <> '00000') AS part_sum,
        count(*) FILTER (WHERE production_m3_symbol = 'x') AS hidden
    FROM w GROUP BY ALL
),

mushroom_sum AS (
    SELECT year, area_code,
        max(production_t) FILTER (WHERE item = '合計') AS total,
        sum(production_t) FILTER (WHERE NOT is_subtotal) AS part_sum,
        count(*) FILTER (WHERE symbol = 'x') AS hidden
    FROM m WHERE year >= 2010 GROUP BY ALL
)

SELECT 'span ' || name AS check_name, n || ' from ' || first_year AS actual, expected::VARCHAR AS expected
FROM span WHERE n <> expected OR first_year <> CASE name WHEN 'roundwood' THEN 2003 ELSE 2005 END

UNION ALL
SELECT 'areas ' || name || ' ' || year, count(DISTINCT area_code)::VARCHAR, '48'
FROM rows_by_year GROUP BY name, year HAVING count(DISTINCT area_code) <> 48

UNION ALL
SELECT 'species ' || year || ' ' || area_code, count(*)::VARCHAR, '9'
FROM w GROUP BY year, area_code HAVING count(*) <> 9

UNION ALL
SELECT 'duplicate ' || name || ' ' || year || ' ' || item || ' ' || area_code, count(*)::VARCHAR, '1'
FROM rows_by_year GROUP BY name, year, item, area_code HAVING count(*) > 1

UNION ALL
SELECT 'uses ' || year || ' ' || species,
    (coalesce(sawnwood_m3, 0) + coalesce(plywood_m3, 0) + coalesce(wood_chips_m3, 0))::VARCHAR, production_m3::VARCHAR
FROM w
WHERE area_code = '00000'
    AND NOT coalesce(abs(coalesce(sawnwood_m3, 0) + coalesce(plywood_m3, 0) + coalesce(wood_chips_m3, 0) - production_m3) <= 3000, false)

UNION ALL
SELECT 'prefectures ' || year || ' ' || species, part_sum::VARCHAR, total::VARCHAR
FROM prefecture_sum WHERE hidden = 0 AND NOT coalesce(abs(part_sum - total) <= 25000, false)

UNION ALL
SELECT 'mushroom items ' || year || ' ' || area_code, part_sum::VARCHAR, total::VARCHAR
FROM mushroom_sum WHERE hidden = 0 AND abs(coalesce(part_sum, 0) - coalesce(total, 0)) > 1

UNION ALL
SELECT 'dry weight ' || year || ' ' || item || ' ' || area_code, production_t::VARCHAR, dry_weight_t::VARCHAR
FROM m
WHERE dry_weight_t IS NOT NULL
    AND abs(production_t - dry_weight_t * CASE item WHEN '乾しいたけ' THEN 7 ELSE 10 END) > 1

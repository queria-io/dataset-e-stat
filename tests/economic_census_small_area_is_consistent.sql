-- 令和3年経済センサス‐活動調査の町丁・大字別の表 (establishments_by_industry_and_small_area) の整合を検証する。
-- 結果が0行ならテスト成功。
--
-- 1. 町丁・大字の全産業の合計が原典の値に一致し、地域 × 産業 × 経営組織が一意
-- 2. 全産業 = 農林漁業 + 大分類 C〜S の和
-- 3. 町丁・大字の行がある市区町村では、町丁・大字の和が市区町村の値に一致する
--
-- 元表は手元でだけ取り込む (load_local.py economic_census_small_area)。元表が無いカタログでは検査しない。

{% if local_source_loaded('economic_census_small_area_industry') %}
WITH t AS (
    SELECT * FROM {{ ref('economic_census_establishments_by_industry_and_small_area') }}
)

SELECT 'total ' || organization_code AS check_name,
    concat_ws(',', count(DISTINCT substr(city_code, 1, 2)), sum(establishments), sum(employees)) AS actual
FROM t
WHERE area_level = 'small_area' AND industry_code = 'AS'
GROUP BY organization_code
HAVING actual <> CASE organization_code WHEN '0' THEN '47,5288891,62427908' ELSE '47,5156063,57949915' END

UNION ALL
SELECT 'duplicate ' || area_code || ' ' || industry_code || ' ' || organization_code, count(*)::VARCHAR
FROM t
GROUP BY area_code, industry_code, organization_code
HAVING count(*) > 1

UNION ALL
SELECT 'industry ' || area_code || ' ' || organization_code,
    (sum(employees) FILTER (WHERE industry_code <> 'AS') - sum(employees) FILTER (WHERE industry_code = 'AS'))::VARCHAR
FROM t
GROUP BY area_code, organization_code
HAVING sum(employees) FILTER (WHERE industry_code <> 'AS') IS DISTINCT FROM sum(employees) FILTER (WHERE industry_code = 'AS')

UNION ALL
SELECT 'city ' || city_code || ' ' || industry_code || ' ' || organization_code,
    (sum(employees) FILTER (WHERE area_level = 'small_area') - sum(employees) FILTER (WHERE area_level <> 'small_area'))::VARCHAR
FROM t
GROUP BY city_code, industry_code, organization_code
HAVING sum(employees) FILTER (WHERE area_level = 'small_area') <> sum(employees) FILTER (WHERE area_level <> 'small_area')
{% else %}
SELECT NULL::VARCHAR AS check_name, NULL::VARCHAR AS actual
WHERE FALSE
{% endif %}

-- 平成27年国勢調査の町丁・字等の境界 (small_area_boundary_parts_2015) の整合を検証する。
-- 結果が0行ならテスト成功。
--
-- 1. 47 都道府県、町丁・字等の数、人口の合計が原典の値に一致する (水面調査区の 68 人を除く)
-- 2. 人口の入る代表の図形 (E1 か記号なし) は、地域コードごとに 1 つ
-- 3. 図形とコードの桁に欠けが無い
--
-- 元表は手元でだけ取り込む (load_local.py census_boundary_2015)。元表が無いカタログでは検査しない。

{% if local_source_loaded('census_boundary_2015') %}
WITH t AS (
    SELECT * FROM {{ ref('boundary_small_area_boundary_parts_2015') }}
)

SELECT 'total' AS check_name,
    concat_ws(',', count(DISTINCT prefecture_code), count(DISTINCT key_code), sum(population)) AS actual
FROM t
HAVING actual <> '47,219059,127094677'
UNION ALL
SELECT 'representative ' || key_code, count(*)::VARCHAR
FROM t
WHERE coalesce(duplicate_symbol, 'E1') = 'E1'
GROUP BY key_code
HAVING count(*) <> 1
UNION ALL
SELECT 'code ' || key_code, city_code
FROM t
WHERE geometry IS NULL OR length(city_code) <> 5 OR length(local_government_code) <> 6 OR NOT starts_with(key_code, city_code)
{% else %}
SELECT NULL AS check_name WHERE FALSE
{% endif %}

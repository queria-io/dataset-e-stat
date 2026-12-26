-- 社会生活基本調査の行動者率 3 表の整合を検証する。結果が0行ならテスト成功。
--
-- 1. 地域の数が種類ごとに合い、標準地域コードが全国と都道府県だけに付く
-- 2. 14地域・大都市圏・都市階級・都道府県の推定人口の和が、それぞれ全国に一致する（丸めで 30 千人まで違ってよい）
-- 3. 就業状態別の表の有業者と職業別の表の総数で、行動者率が一致する
--
-- 元表は手元でだけ取り込む (load_local.py time_use_participation)。元表が無いカタログでは検査しない。

{% if local_source_loaded('time_use_participation_age') and local_source_loaded('time_use_participation_employment') and local_source_loaded('time_use_participation_occupation') %}
WITH age AS (
    SELECT * FROM {{ ref('time_use_leisure_participation_by_age_and_area') }}
),

populations AS (
    SELECT DISTINCT area_level, area_name, sex_code, population_thousands
    FROM age
    WHERE age_class_code = '0'
),

employed AS (
    SELECT * FROM {{ ref('time_use_leisure_participation_by_employment_status_and_prefecture') }}
    WHERE employment_status_code = '1' AND age_class_code = '0'
),

occupation AS (
    SELECT * FROM {{ ref('time_use_leisure_participation_by_occupation_and_prefecture') }}
    WHERE occupation_code = '0'
)

SELECT 'areas ' || area_level AS check_name, count(DISTINCT area_name)::VARCHAR AS actual
FROM age
GROUP BY area_level
HAVING count(DISTINCT area_name) <> CASE area_level
        WHEN 'national' THEN 1 WHEN 'prefecture' THEN 47 WHEN 'region' THEN 14
        WHEN 'metropolitan_area' THEN 12 WHEN 'city_size' THEN 5 ELSE 2 END
    OR count(DISTINCT area_code) <> CASE area_level WHEN 'national' THEN 1 WHEN 'prefecture' THEN 47 ELSE 0 END

UNION ALL
SELECT 'population ' || p.area_level || ' ' || p.sex_code, (sum(p.population_thousands) - any_value(n.population_thousands))::VARCHAR
FROM populations AS p
JOIN populations AS n ON n.area_level = 'national' AND n.sex_code = p.sex_code
GROUP BY p.area_level, p.sex_code
HAVING abs(sum(p.population_thousands) - any_value(n.population_thousands)) > 30

UNION ALL
SELECT 'tables ' || area_name || ' ' || sex_code || ' ' || activity_group || ' ' || activity_code,
    concat_ws(',', employed.participation_rate, occupation.participation_rate)
FROM employed
FULL JOIN occupation USING (area_level, area_name, sex_code, activity_group, activity_code)
WHERE employed.participation_rate IS DISTINCT FROM occupation.participation_rate
{% else %}
SELECT NULL::VARCHAR AS check_name, NULL::VARCHAR AS actual
WHERE FALSE
{% endif %}

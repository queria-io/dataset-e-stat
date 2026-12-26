-- 就業構造基本調査の所得階級別の 2 表の整合を検証する。結果が0行ならテスト成功。
--
-- 1. 地域が全国1・都道府県47・市86で、標準地域コードがすべて付く
-- 2. 都道府県の和が全国に一致する（100人単位の丸めで1,000人まで違ってよい）
-- 3. 2 表の総数が、地域・男女・従業上の地位・所得階級ごとに一致する
--
-- 元表は手元でだけ取り込む (load_local.py employment_structure_income)。元表が無いカタログでは検査しない。

{% if local_source_loaded('employment_structure_income_age') and local_source_loaded('employment_structure_income_occupation') %}
WITH age AS (
    SELECT * FROM {{ ref('employment_structure_employed_persons_by_income_and_age') }}
    WHERE marital_status_code = '0' AND age_class_code = '00'
),

occupation AS (
    SELECT * FROM {{ ref('employment_structure_employed_persons_by_income_and_occupation') }}
    WHERE occupation_code = '00'
)

SELECT 'areas ' || area_level AS check_name, count(DISTINCT area_code)::VARCHAR AS actual
FROM age
GROUP BY area_level
HAVING count(DISTINCT area_code) <> CASE area_level WHEN 'national' THEN 1 WHEN 'prefecture' THEN 47 ELSE 86 END
    OR count(*) <> count(area_code)

UNION ALL
SELECT 'national ' || sex_code || ' ' || employment_status_code || ' ' || income_class_code,
    (sum(persons) FILTER (WHERE area_level = 'prefecture') - sum(persons) FILTER (WHERE area_level = 'national'))::VARCHAR
FROM age
GROUP BY sex_code, employment_status_code, income_class_code
HAVING abs(sum(persons) FILTER (WHERE area_level = 'prefecture') - sum(persons) FILTER (WHERE area_level = 'national')) > 1000

UNION ALL
SELECT 'tables ' || area_code || ' ' || sex_code || ' ' || employment_status_code || ' ' || income_class_code,
    concat_ws(',', age.persons, occupation.persons)
FROM age
FULL JOIN occupation USING (area_code, sex_code, employment_status_code, income_class_code)
WHERE age.persons IS DISTINCT FROM occupation.persons
{% else %}
SELECT NULL::VARCHAR AS check_name, NULL::VARCHAR AS actual
WHERE FALSE
{% endif %}

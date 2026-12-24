-- 令和7年国勢調査の小地域集計の整合を検証する。結果が0行ならテスト成功。
--
-- 1. area_level と secrecy が全行に付いている (桁数や秘匿の区分が変わると NULL が混ざる)
-- 2. 市区町村の合計と町丁・字等の合計が、人口・日本人人口・一般世帯数で一致する
--    (秘匿の地域の値は、同じ市区町村の合算先の地域に含まれる)
-- 3. 市区町村の人口・世帯数が population_and_households_by_city_2025 と一致する
-- 4. 年齢の5歳階級と不詳の合計が総数に、男と女の合計が総数に一致する
-- 5. 世帯の3表の内訳の合計が、それぞれの総数に一致する
-- 6. 秘匿の地域の合算先が、同じ表に合算の地域としてある

WITH area AS (
    SELECT *, SUBSTR(area_code, 1, 5) AS city_code
    FROM {{ ref('census_population_and_households_by_small_area_2025') }}
),

city AS (
    SELECT
        city_code,
        SUM(population) FILTER (WHERE area_level = 'municipality') AS population_of_city,
        SUM(population) FILTER (WHERE area_level = 'small_area') AS population_of_areas,
        SUM(population_japanese) FILTER (WHERE area_level = 'municipality') AS japanese_of_city,
        SUM(population_japanese) FILTER (WHERE area_level = 'small_area') AS japanese_of_areas,
        SUM(households_general) FILTER (WHERE area_level = 'municipality') AS general_of_city,
        SUM(households_general) FILTER (WHERE area_level = 'small_area') AS general_of_areas
    FROM area
    GROUP BY city_code
),

age AS (
    SELECT
        area_code,
        sex,
        SUM(value) FILTER (WHERE age_level = 'total') AS total,
        SUM(value) FILTER (WHERE age_level IN ('five_year', 'unknown')) AS classes
    FROM {{ ref('census_population_by_age_and_small_area_2025') }}
    GROUP BY area_code, sex
),

age_by_area AS (
    SELECT
        area_code,
        SUM(total) FILTER (WHERE sex = 'total') AS total,
        SUM(total) FILTER (WHERE sex <> 'total') AS male_and_female
    FROM age
    GROUP BY area_code
),

household AS (
{%- for name, column, total, parts in [
    ('family_type', 'family_type', '一般世帯総数', ['親族世帯', '非親族を含む世帯', '単独世帯', '世帯の家族類型「不詳」']),
    ('tenure', 'tenure', '一般世帯総数', ['住宅に住む一般世帯', '住宅以外に住む一般世帯', '住居の種類「不詳」']),
    ('tenure_of_dwelling', 'tenure', '主世帯', ['持ち家', '公営・都市再生機構・公社の借家', '民営借家', '給与住宅']),
    ('building_type', 'building_type', '主世帯数', ['一戸建', '長屋建', '共同住宅', 'その他'])
] %}
    SELECT
        '{{ name }}' AS name,
        area_code,
        SUM(value) FILTER (WHERE LTRIM({{ column }}, '　') = '{{ total }}') AS total,
        SUM(value) FILTER (WHERE LTRIM({{ column }}, '　') IN ('{{ parts | join("', '") }}')) AS parts
    FROM {{ ref('census_households_by_' ~ column ~ '_and_small_area_2025') }}
    GROUP BY area_code
    {{ 'UNION ALL' if not loop.last }}
{%- endfor %}
)

SELECT 'area_level or secrecy is null' AS failure, area_code
FROM area WHERE area_level IS NULL OR secrecy IS NULL
UNION ALL
SELECT 'small areas do not add up to municipality', city_code
FROM city
WHERE population_of_areas IS DISTINCT FROM population_of_city
   OR japanese_of_areas IS DISTINCT FROM japanese_of_city
   OR general_of_areas IS DISTINCT FROM general_of_city
UNION ALL
SELECT 'municipality differs from population_and_households_by_city_2025', area.area_code
FROM area
JOIN {{ ref('census_population_and_households_by_city_2025') }} AS published USING (area_code)
WHERE area.population <> published.population OR area.households <> published.households
UNION ALL
SELECT 'age classes do not add up to total', area_code
FROM age WHERE classes IS DISTINCT FROM total
UNION ALL
SELECT 'male and female do not add up to total', area_code
FROM age_by_area WHERE male_and_female IS DISTINCT FROM total
UNION ALL
SELECT name || ' does not add up to total', area_code
FROM household WHERE parts IS DISTINCT FROM total
UNION ALL
SELECT 'merged_into_area_code is not a merged area', suppressed.area_code
FROM area AS suppressed
LEFT JOIN area AS merged ON merged.area_code = suppressed.merged_into_area_code
WHERE suppressed.merged_into_area_code IS NOT NULL AND merged.secrecy IS DISTINCT FROM '合算'

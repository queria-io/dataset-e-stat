{# 原典の市のコードは都道府県ごとの通し番号（011 = 札幌市）なので、都道府県と名前で標準地域コードを引く。 #}
WITH cities AS (
    SELECT area_code, area_name
    FROM {{ ref('census_population_and_households_by_city_2020') }}
    WHERE area_level = 'city'
    GROUP BY ALL
)

SELECT
    CASE WHEN t.area_level = 'city' THEN cities.area_code ELSE rpad(t.area, 5, '0') END AS area_code,
    t.area_name,
    t.area_level,
    t.sex_code,
    t.sex,
    t.marital_status_code,
    t.marital_status,
    t.employment_status_code,
    t.employment_status,
    t.income_class_code,
    t.income_class,
    t.age_class_code,
    t.age_class,
    t.persons,
    t.source_url
FROM {{ ref('stg_employment_structure_income_age') }} AS t
LEFT JOIN cities
    ON t.area_level = 'city' AND substr(cities.area_code, 1, 2) = substr(t.area, 1, 2) AND cities.area_name = t.area_name

-- 令和7年国勢調査の移動人口の 2 表 (population_by_previous_residence_and_city_2025・
-- population_by_residence_duration_and_city_2025) の整合を検証する。結果が0行ならテスト成功。
--
-- 1. area_level が全行に付き、1 地域が男女 2 × 年齢 21 (居住期間は 7) 行そろう
-- 2. 落とした総数の行と、残した行の合計が、区分ごとに一致する (区分のコードが振り直されると崩れる)
-- 3. 5年前の常住地の内訳の合計が人口に一致する。原典の「-」を 0 とした根拠もここで確かめる
-- 4. 転入・転出が、area_level ごとの範囲 (区・市町村・政令指定都市・都道府県) の内訳の和に一致する
-- 5. 5年前の常住者 = 現住所 + 国内での移動。国内での移動の内訳は行き先の側で閉じる
-- 6. 都道府県だけ、市と町村だけの合計がそれぞれ全国に一致する
-- 7. 2 つの表が、地域 × 男女で一致する
-- 8. 区の間の移動の列は、区と、区を持つ市だけに値が入る (町村と区の無い市は NULL)

{% set columns = [
    'population', 'population_same_address', 'population_moved_within_city',
    'population_moved_within_ward', 'population_moved_from_other_ward',
    'population_moved_from_same_prefecture', 'population_moved_from_other_prefecture',
    'population_moved_from_abroad', 'population_previous_city_unknown',
    'population_migration_status_unknown', 'in_migrants'
] %}

WITH age AS (
    SELECT
        area_code,
        sex_code,
        ANY_VALUE(area_level) AS area_level,
        ANY_VALUE(parent_area) AS parent_area,
        COUNT(*) AS classes,
        {% for c in columns %}
        SUM({{ c }}) AS {{ c }},
        {% endfor %}
        SUM(population_5_years_ago) AS population_5_years_ago,
        SUM(population_5_years_ago_moved) AS population_5_years_ago_moved,
        SUM(population_moved_to_other_ward) AS population_moved_to_other_ward,
        SUM(population_moved_to_same_prefecture) AS population_moved_to_same_prefecture,
        SUM(population_moved_to_other_prefecture) AS population_moved_to_other_prefecture,
        SUM(out_migrants) AS out_migrants
    FROM {{ ref('census_population_by_previous_residence_and_city_2025') }}
    GROUP BY area_code, sex_code
),

duration AS (
    SELECT
        area_code,
        sex_code,
        ANY_VALUE(area_level) AS area_level,
        COUNT(*) AS classes,
        {% for c in columns %}
        SUM({{ c }}) AS {{ c }}{{ "," if not loop.last }}
        {% endfor %}
    FROM {{ ref('census_population_by_residence_duration_and_city_2025') }}
    GROUP BY area_code, sex_code
),

source_totals AS (
    SELECT
        area,
        sex_code,
        MAX(value) FILTER (WHERE residence_code = '0') AS population,
        COALESCE(MAX(value) FILTER (WHERE residence_code = '0R1'), 0) AS in_migrants,
        COALESCE(MAX(value) FILTER (WHERE residence_code = '1'), 0) AS population_5_years_ago,
        COALESCE(MAX(value) FILTER (WHERE residence_code = '1R1'), 0) AS out_migrants
    FROM {{ ref('stg_census_2025_previous_residence_age') }}
    WHERE sex_code IN ('1', '2') AND age_code = '00'
    GROUP BY area, sex_code
)

SELECT 'rows or area_level are missing' AS failure, area_code, sex_code
FROM age WHERE classes <> 21 OR area_level IS NULL
UNION ALL
SELECT 'rows or area_level are missing (duration)', area_code, sex_code
FROM duration WHERE classes <> 7 OR area_level IS NULL
UNION ALL
SELECT 'classes do not add up to the source total', s.area, s.sex_code
FROM source_totals AS s
LEFT JOIN age ON age.area_code = s.area AND age.sex_code = s.sex_code
WHERE age.population IS DISTINCT FROM s.population
   OR age.in_migrants IS DISTINCT FROM s.in_migrants
   OR age.population_5_years_ago IS DISTINCT FROM s.population_5_years_ago
   OR COALESCE(age.out_migrants, 0) IS DISTINCT FROM s.out_migrants
UNION ALL
SELECT 'previous residences do not add up to population', area_code, sex_code
FROM age
WHERE population IS DISTINCT FROM
    population_same_address + population_moved_within_city + population_moved_from_same_prefecture
    + population_moved_from_other_prefecture + population_moved_from_abroad
    + population_previous_city_unknown + population_migration_status_unknown
UNION ALL
SELECT 'migrants do not match their scope', area_code, sex_code
FROM age
WHERE in_migrants IS DISTINCT FROM population_moved_from_abroad + CASE
        WHEN area_level = 'national' THEN 0
        WHEN area_level = 'prefecture' THEN population_moved_from_other_prefecture
        ELSE population_moved_from_same_prefecture + population_moved_from_other_prefecture
            + CASE WHEN area_level = 'ward' THEN population_moved_from_other_ward ELSE 0 END
    END
   OR out_migrants IS DISTINCT FROM CASE
        WHEN area_level = 'national' THEN NULL
        WHEN area_level = 'prefecture' THEN population_moved_to_other_prefecture
        ELSE population_moved_to_same_prefecture + population_moved_to_other_prefecture
            + CASE WHEN area_level = 'ward' THEN population_moved_to_other_ward ELSE 0 END
    END
UNION ALL
SELECT 'wards do not add up', area_code, sex_code
FROM age
WHERE area_level = 'ward'
  AND population_moved_within_city IS DISTINCT FROM
    population_moved_within_ward + population_moved_from_other_ward
UNION ALL
SELECT 'ward columns do not match the areas with wards', area_code, sex_code
FROM age
WHERE area_level IN ('city', 'ward', 'town_village')
  AND (
    area_level = 'ward' OR area_code IN (SELECT parent_area FROM age WHERE area_level = 'ward')
  ) IS DISTINCT FROM (
    population_moved_within_ward IS NOT NULL
    AND population_moved_from_other_ward IS NOT NULL
    AND population_moved_to_other_ward IS NOT NULL
  )
UNION ALL
SELECT 'population_5_years_ago does not add up', area_code, sex_code
FROM age
WHERE population_5_years_ago IS DISTINCT FROM
        population_same_address + population_5_years_ago_moved
   OR population_5_years_ago_moved IS DISTINCT FROM
        population_moved_to_same_prefecture + population_moved_to_other_prefecture
        + CASE
            WHEN area_level = 'ward' THEN population_moved_within_ward + population_moved_to_other_ward
            WHEN area_level = 'national' THEN population_moved_within_city + population_previous_city_unknown
            ELSE population_moved_within_city
        END
UNION ALL
SELECT 'levels do not add up to national', NULL, sex_code
FROM age
GROUP BY sex_code
HAVING SUM(population) FILTER (WHERE area_level = 'national')
        IS DISTINCT FROM SUM(population) FILTER (WHERE area_level = 'prefecture')
    OR SUM(population) FILTER (WHERE area_level = 'national')
        IS DISTINCT FROM SUM(population) FILTER (WHERE area_level IN ('city', 'town_village'))
UNION ALL
SELECT 'two tables differ', COALESCE(age.area_code, duration.area_code), COALESCE(age.sex_code, duration.sex_code)
FROM age
FULL JOIN duration ON age.area_code = duration.area_code AND age.sex_code = duration.sex_code
WHERE {% for c in columns %}age.{{ c }} IS DISTINCT FROM duration.{{ c }}{{ "\n   OR " if not loop.last }}{% endfor %}

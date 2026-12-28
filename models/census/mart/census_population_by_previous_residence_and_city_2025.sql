{# 地域 × 男女 × 年齢階級 1 行。総数と再掲の行は落とすので、列はどれもそのまま合計できる。
   原典は今の常住者(0 で始まる区分)と5年前の常住者(1 で始まる区分)を同じ軸に縦に並べている。
   全国の転出(1R1)は原典に無いので NULL にする。 #}
WITH residents AS (
    SELECT *, {{ e_stat_previous_residence_has_wards() }} AS has_wards
    FROM {{ ref('stg_census_2025_previous_residence_age') }}
)

SELECT
    area AS area_code,
    ANY_VALUE(area_name) AS area_name,
    ANY_VALUE(area_level) AS area_level,
    ANY_VALUE(parent_area) AS parent_area,
    sex_code,
    ANY_VALUE(sex) AS sex,
    age_code,
    ANY_VALUE(age_class) AS age_class,
    CASE
        WHEN age_code BETWEEN '01' AND '20' THEN (CAST(age_code AS INTEGER) - 1) * 5
    END AS age_from,
    CASE
        WHEN age_code BETWEEN '01' AND '19' THEN CAST(age_code AS INTEGER) * 5 - 1
    END AS age_to,
    {{ e_stat_previous_residence_columns() }},
    {{ e_stat_previous_residence_count('1') }} AS population_5_years_ago,
    {{ e_stat_previous_residence_count('101') }} AS population_5_years_ago_moved,
    {{ e_stat_previous_residence_ward_count('1011') }} AS population_moved_to_other_ward,
    {{ e_stat_previous_residence_count('1012') }} AS population_moved_to_same_prefecture,
    {{ e_stat_previous_residence_count('1013') }} AS population_moved_to_other_prefecture,
    CASE WHEN area <> '00000' THEN {{ e_stat_previous_residence_count('1R1') }} END AS out_migrants
FROM residents
WHERE sex_code IN ('1', '2') AND age_code BETWEEN '01' AND '21'
GROUP BY area, sex_code, age_code

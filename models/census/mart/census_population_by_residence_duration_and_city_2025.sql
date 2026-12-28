{# 地域 × 男女 × 居住期間 1 行。総数の行は落とすので、列はどれもそのまま合計できる。 #}
WITH residents AS (
    SELECT *, {{ e_stat_previous_residence_has_wards() }} AS has_wards
    FROM {{ ref('stg_census_2025_residence_duration') }}
)

SELECT
    area AS area_code,
    ANY_VALUE(area_name) AS area_name,
    ANY_VALUE(area_level) AS area_level,
    ANY_VALUE(parent_area) AS parent_area,
    sex_code,
    ANY_VALUE(sex) AS sex,
    residence_duration_code,
    ANY_VALUE(residence_duration) AS residence_duration,
    {{ e_stat_previous_residence_columns() }}
FROM residents
WHERE sex_code IN ('1', '2') AND residence_duration_code BETWEEN '1' AND '7'
GROUP BY area, sex_code, residence_duration_code

-- 都道府県名を標準地域コードの一覧から当てる。全国の行は原典の見出しのまま
WITH prefecture AS (
    SELECT prefecture_code, prefecture
    FROM {{ ref('current_area') }}
    WHERE area_kind = 'prefecture'
)

SELECT
    s.year,
    s.age,
    s.sex_code,
    s.sex,
    s.area AS area_code,
    COALESCE(p.prefecture, s.area_label) AS area_name,
    s.prefecture_code,
    s.height_mean,
    s.height_standard_deviation,
    s.weight_mean,
    s.weight_standard_deviation,
    s.sitting_height_mean,
    s.sitting_height_standard_deviation
FROM {{ ref('stg_school_health_growth_by_prefecture') }} s
LEFT JOIN prefecture p ON p.prefecture_code = s.prefecture_code

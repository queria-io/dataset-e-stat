-- 都道府県名を標準地域コードの一覧から当てる。全国の行は原典の見出しのまま
WITH prefecture AS (
    SELECT prefecture_code, prefecture
    FROM {{ ref('current_area') }}
    WHERE area_kind = 'prefecture'
)

SELECT
    s.year,
    s.school_type,
    s.school_type_name,
    s.founder_code,
    s.founder,
    s.area AS area_code,
    COALESCE(p.prefecture, s.area_label) AS area_name,
    s.prefecture_code,
    s.grade,
    s.sex_code,
    s.sex,
    s.students
FROM {{ ref('stg_school_enrollment_by_grade') }} s
LEFT JOIN prefecture p ON p.prefecture_code = s.prefecture_code

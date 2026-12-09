SELECT
    r.survey_year AS year,
    r.school_type,
    CASE r.school_type WHEN 'elementary' THEN '小学校' WHEN 'junior_high' THEN '中学校' END AS school_type_name,
    a.area AS area_code,
    a.area_name,
    a.area_level,
    a.prefecture_code,
    a.city_code,
    r.position,
    CASE r.sex WHEN '計' THEN '0' WHEN '男' THEN '1' WHEN '女' THEN '2' END AS sex_code,
    r.sex,
    r.value AS teachers
FROM {{ ref('stg_school_municipality_teachers') }} r
JOIN {{ ref('school_municipality_area') }} a
    ON a.prefecture_name = r.prefecture_name
    AND a.municipality_code IS NOT DISTINCT FROM r.municipality_code
    AND a.municipality_name IS NOT DISTINCT FROM r.municipality_name

SELECT
    area AS area_code,
    area_name,
    {{ e_stat_area_level('area') }} AS area_level,
    item_code,
    age_class,
    sex,
    age_level,
    age_from,
    age_to,
    cat02,
    CASE cat02 WHEN '1' THEN '無し' WHEN '2' THEN '合算' WHEN '3' THEN '秘匿' END AS secrecy,
    '人' AS unit,
    value
FROM {{ ref('stg_census_2025_small_area_age') }}

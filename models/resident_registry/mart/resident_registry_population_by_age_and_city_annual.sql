-- population_by_city_annual と同じく、全国計・都道府県・市区町村 (郡・政令市とその区・
-- 東京都の島しょ集計を含む) の行が同じ表に縦に並ぶ。
SELECT
    reference_date,
    year,
    resident_kind,
    area_level,
    area_code,
    local_government_code,
    prefecture,
    city_and_county,
    sex,
    age_from,
    age_to,
    population
FROM {{ ref('stg_resident_population_by_age') }}
ORDER BY year, resident_kind, local_government_code NULLS FIRST, sex, age_from

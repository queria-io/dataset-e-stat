-- 団体コード(6桁)から標準地域コード(5桁)を切り出す。stg_resident_population と同じ。
SELECT
    reference_date,
    year,
    resident_kind,
    area_level,
    lg_code AS local_government_code,
    LEFT(lg_code, 5) AS area_code,
    pref_name AS prefecture,
    municipality_name AS city_and_county,
    sex,
    age_from,
    age_to,
    population
FROM {{ ref('raw_resident_population_by_age') }}

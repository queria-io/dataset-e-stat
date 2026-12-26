SELECT
    area_code,
    area_name,
    {{ e_stat_area_level('area_code') }} AS area_level,
    occupation_code,
    occupation,
    secrecy_code,
    secrecy,
    merged_into_area_code,
    employed_persons,
    source_url
FROM {{ ref('stg_census_small_area_occupation') }}

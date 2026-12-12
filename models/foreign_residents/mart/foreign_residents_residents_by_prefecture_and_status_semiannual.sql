SELECT
    as_of_date, area_code, prefecture_code, prefecture, region_code, nationality_code,
    nationality_name, residence_status_code, residence_status_name, sex_code, sex,
    age, age_group, resident_count, source_sha256
FROM {{ ref('stg_foreign_residents_prefecture') }}
ORDER BY as_of_date, prefecture_code, nationality_code, residence_status_code, sex_code, age

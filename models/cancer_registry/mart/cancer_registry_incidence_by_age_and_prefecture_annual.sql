SELECT
    year,
    site_code,
    site,
    sex,
    area_code,
    area_name,
    prefecture_code,
    age_from,
    age_to,
    new_cases,
    source_sha256
FROM {{ ref('stg_cancer_registry_incidence') }}
ORDER BY site_code, area_code, year, sex, age_from

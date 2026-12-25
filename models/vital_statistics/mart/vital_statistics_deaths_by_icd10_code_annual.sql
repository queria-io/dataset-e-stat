SELECT
    year,
    level,
    icd10_code,
    category_code,
    chapter_code,
    cause_name,
    deaths,
    deaths_male,
    deaths_female
FROM {{ ref('stg_vital_statistics_deaths_icd10') }}

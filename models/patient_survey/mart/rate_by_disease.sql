SELECT
    disease_code,
    disease_kind,
    chapter_no,
    chapter_name,
    disease_name,
    prefecture_code,
    prefecture_name,
    care_code,
    care_type,
    facility_type,
    year,
    rate_per_100k
FROM {{ ref('stg_patient_survey_rate_by_disease') }}

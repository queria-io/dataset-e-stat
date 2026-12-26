{# 傷病基本分類の総数の行（コードなし）は、足し上げの検査にだけ使う #}
SELECT
    2023 AS year,
    icd10_code,
    category_code,
    disease_name,
    total_patients,
    patients_per_day,
    inpatients_per_day,
    outpatients_per_day,
    first_visit_outpatients_per_day,
    return_visit_outpatients_per_day,
    average_visit_interval_days
FROM {{ ref('stg_patient_survey_patients_by_icd10') }}
WHERE icd10_code IS NOT NULL

{% if local_source_loaded('foreign_residents_prefecture') %}
SELECT
    as_of_date, prefecture_code, prefecture_name, nationality_code, nationality_name,
    residence_status_code, residence_status_name, sex_code, sex, age, resident_count, source_sha256
FROM {{ source('estat_source', 'foreign_residents_prefecture') }}
{% else %}
SELECT
    NULL::DATE AS as_of_date, NULL::VARCHAR AS prefecture_code, NULL::VARCHAR AS prefecture_name,
    NULL::VARCHAR AS nationality_code, NULL::VARCHAR AS nationality_name,
    NULL::VARCHAR AS residence_status_code, NULL::VARCHAR AS residence_status_name,
    NULL::VARCHAR AS sex_code, NULL::VARCHAR AS sex, NULL::INTEGER AS age,
    NULL::BIGINT AS resident_count, NULL::VARCHAR AS source_sha256
WHERE FALSE
{% endif %}

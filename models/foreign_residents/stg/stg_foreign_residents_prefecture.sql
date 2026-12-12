SELECT
    as_of_date,
    CASE WHEN prefecture_code <> '48' THEN prefecture_code || '000' END AS area_code,
    nullif(prefecture_code, '48') AS prefecture_code,
    prefecture_code AS source_prefecture_code,
    prefecture_name AS prefecture,
    left(nationality_code, 2) AS region_code,
    nationality_code,
    nationality_name,
    residence_status_code,
    residence_status_name,
    sex_code,
    sex,
    age::INTEGER AS age,
    CASE
        WHEN age = 80 THEN '80歳以上'
        ELSE (age // 5 * 5)::VARCHAR || '～' || (age // 5 * 5 + 4)::VARCHAR || '歳'
    END AS age_group,
    resident_count,
    source_sha256
FROM {{ ref('raw_foreign_residents_prefecture') }}

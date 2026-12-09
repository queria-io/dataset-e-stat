SELECT
    year,
    month,
    basis,
    is_seasonally_adjusted,
    area AS area_code,
    area_name,
    prefecture_code,
    new_job_openings,
    new_applications,
    active_job_openings,
    active_applicants,
    new_openings_ratio,
    active_openings_ratio,
    source_sha256
FROM {{ ref('stg_job_placement_prefecture') }}
WHERE period_type = 'month'
ORDER BY basis, is_seasonally_adjusted, area, year, month

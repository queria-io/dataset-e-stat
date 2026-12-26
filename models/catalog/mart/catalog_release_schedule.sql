SELECT
    stat_code,
    stat_name,
    release_title,
    organization_name,
    release_date,
    release_time,
    date_precision,
    release_from,
    release_to,
    release_date_text,
    source_url
FROM {{ ref('stg_release_schedule') }}
ORDER BY release_from, release_to, release_time, stat_code, release_title

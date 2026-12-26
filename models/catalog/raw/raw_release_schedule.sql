SELECT
    stat_code,
    release_key,
    title,
    organization_name,
    release_date_text,
    release_from,
    release_to,
    date_precision,
    release_time,
    last_seen_on
FROM {{ source('estat_source', 'release_schedule') }}

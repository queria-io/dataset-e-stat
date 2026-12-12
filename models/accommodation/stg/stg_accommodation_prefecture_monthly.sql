SELECT
    month, prefecture_code, guest_nights, foreign_guest_nights,
    release_status, source_url, source_sha256
FROM {{ ref('raw_accommodation_prefecture_monthly') }}
WHERE prefecture_code <> '00'

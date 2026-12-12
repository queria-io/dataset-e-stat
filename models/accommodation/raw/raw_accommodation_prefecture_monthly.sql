SELECT
    month, prefecture_code, guest_nights, foreign_guest_nights,
    release_status, source_url, source_sha256
FROM read_parquet('data/accommodation/prefecture_monthly.parquet')

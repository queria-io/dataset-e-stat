WITH data AS (
    SELECT * FROM {{ ref('accommodation_guest_nights_by_prefecture_monthly') }}
), files AS (
    SELECT * FROM {{ ref('accommodation_source_files') }}
), months AS (
    SELECT UNNEST(generate_series(DATE '2015-01-01', COALESCE(MAX(month), DATE '2015-01-01'), INTERVAL '1 month')) AS month
    FROM data
)
SELECT 'month_coverage' AS problem
FROM months
LEFT JOIN data USING (month)
GROUP BY months.month
HAVING COUNT(data.prefecture_code) <> 47
    OR COUNT(DISTINCT data.prefecture_code) <> 47
    OR COUNT(DISTINCT data.release_status) <> 1
    OR COUNT(DISTINCT data.source_url) <> 1
    OR COUNT(DISTINCT data.source_sha256) <> 1
UNION ALL
SELECT 'data_value'
FROM data
WHERE month IS NULL OR day(month) <> 1 OR month < DATE '2015-01-01'
    OR prefecture_code IS NULL OR NOT regexp_full_match(prefecture_code, '0[1-9]|[1-3][0-9]|4[0-7]')
    OR guest_nights < 0 OR foreign_guest_nights < 0 OR foreign_guest_nights > guest_nights
    OR release_status IS NULL OR release_status NOT IN ('final', 'second_preliminary')
UNION ALL
SELECT 'source_key'
FROM files
GROUP BY source_url, sha256
HAVING COUNT(*) <> 1 OR source_url IS NULL OR sha256 IS NULL
UNION ALL
SELECT 'missing_source'
FROM data
LEFT JOIN files ON data.source_url = files.source_url AND data.source_sha256 = files.sha256
WHERE files.sha256 IS NULL

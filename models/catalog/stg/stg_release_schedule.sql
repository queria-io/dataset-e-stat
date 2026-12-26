-- 最新の一覧にある予定と、公表日を過ぎるまで一覧にあった予定だけを残す。
-- 公表日より前に一覧から消えた行は、日程が変わったか取りやめになった予定
SELECT
    stat_code,
    -- 題名は「統計の名前 公表するもの」の形。統計の名前だけの予定もある
    split_part(title, ' ', 1) AS stat_name,
    nullif(substr(title, length(split_part(title, ' ', 1)) + 2), '') AS release_title,
    organization_name,
    CASE WHEN date_precision = 'day' THEN release_from END AS release_date,
    release_time,
    date_precision,
    release_from,
    release_to,
    release_date_text,
    'https://www.e-stat.go.jp/release-calendar/detail/' || stat_code || '/' || release_key AS source_url
FROM {{ ref('raw_release_schedule') }}
QUALIFY last_seen_on = max(last_seen_on) OVER () OR last_seen_on >= release_to

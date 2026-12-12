SELECT
    month, prefecture_code, source_region_code, source_prefecture_name,
    accident_count_provisional, fatality_count_final, injured_count_provisional,
    stat_infid, source_sha256
FROM {{ ref('raw_traffic_accident_prefecture_monthly') }}
WHERE prefecture_code <> '00'

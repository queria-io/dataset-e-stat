SELECT
    month, prefecture_code, source_region_code, source_prefecture_name,
    accident_count_provisional, fatality_count_final, injured_count_provisional,
    stat_infid, source_sha256
FROM {{ ref('stg_traffic_accident_prefecture_monthly') }}
ORDER BY month, prefecture_code

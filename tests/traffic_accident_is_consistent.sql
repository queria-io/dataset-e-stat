WITH monthly AS (
    SELECT
        month,
        count(*) AS rows,
        count(DISTINCT prefecture_code) AS prefectures,
        count(DISTINCT stat_infid) AS files,
        count(DISTINCT source_sha256) AS versions,
        sum(accident_count_provisional) AS accidents,
        sum(fatality_count_final) AS fatalities,
        sum(injured_count_provisional) AS injured
    FROM {{ ref('traffic_accident_accidents_by_prefecture_monthly') }}
    GROUP BY month
),
national AS (
    SELECT
        month,
        count(*) AS rows,
        max(accident_count_provisional) AS accidents,
        max(fatality_count_final) AS fatalities,
        max(injured_count_provisional) AS injured
    FROM {{ ref('raw_traffic_accident_prefecture_monthly') }}
    WHERE prefecture_code = '00'
    GROUP BY month
)
SELECT coalesce(m.month, n.month) AS month, 'monthly coverage or totals' AS problem
FROM monthly AS m
FULL OUTER JOIN national AS n USING (month)
WHERE m.rows IS DISTINCT FROM 47 OR m.prefectures IS DISTINCT FROM 47 OR n.rows IS DISTINCT FROM 1
    OR m.files IS DISTINCT FROM 1 OR m.versions IS DISTINCT FROM 1
    OR m.accidents IS DISTINCT FROM n.accidents
    OR m.fatalities IS DISTINCT FROM n.fatalities
    OR m.injured IS DISTINCT FROM n.injured
UNION ALL
SELECT m.month, 'row or source file' AS problem
FROM {{ ref('traffic_accident_accidents_by_prefecture_monthly') }} AS m
LEFT JOIN {{ ref('traffic_accident_source_files') }} AS f
    ON f.sha256 = m.source_sha256
    AND f.source_url = 'https://www.e-stat.go.jp/stat-search/file-download?fileKind=1&statInfId=' || m.stat_infid
WHERE f.source_url IS NULL
    OR m.prefecture_code IS NULL OR NOT regexp_full_match(m.prefecture_code, '0[1-9]|[1-3][0-9]|4[0-7]')
    OR m.source_region_code IS NULL OR m.source_prefecture_name IS NULL
    OR m.accident_count_provisional IS NULL OR m.accident_count_provisional < 0
    OR m.fatality_count_final IS NULL OR m.fatality_count_final < 0
    OR m.injured_count_provisional IS NULL OR m.injured_count_provisional < 0

UNION ALL
SELECT NULL::DATE, 'no monthly rows'
WHERE NOT EXISTS (SELECT 1 FROM monthly)
UNION ALL
SELECT NULL::DATE, 'duplicate source file'
FROM {{ ref('traffic_accident_source_files') }}
GROUP BY source_url, sha256
HAVING count(*) > 1

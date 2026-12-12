WITH residents AS (
    SELECT * FROM {{ ref('foreign_residents_residents_by_prefecture_and_status_semiannual') }}
), files AS (
    SELECT * FROM {{ ref('foreign_residents_source_files') }}
), periods AS (
    SELECT DISTINCT as_of_date FROM residents
), expected_periods AS (
    SELECT last_day(month_start)::DATE AS as_of_date
    FROM generate_series(
        DATE '2024-06-01',
        (SELECT date_trunc('month', max(as_of_date)) FROM periods),
        INTERVAL '6 months'
    ) AS series(month_start)
), failures AS (
    SELECT '重複キー' AS problem, as_of_date
    FROM residents
    GROUP BY as_of_date, source_prefecture_code, nationality_code, residence_status_code, sex_code, age
    HAVING count(*) > 1

    UNION ALL
    SELECT '都道府県が不足、または同一半期に複数の配布ファイル', as_of_date
    FROM residents
    GROUP BY as_of_date
    HAVING count(DISTINCT source_prefecture_code) <> 48 OR count(DISTINCT source_sha256) <> 1

    UNION ALL
    SELECT '半期の欠落', as_of_date
    FROM expected_periods
    ANTI JOIN periods USING (as_of_date)

    UNION ALL
    SELECT '半期・分類・人数・出典の不整合', as_of_date
    FROM residents
    WHERE resident_count IS NULL OR resident_count <= 0
        OR as_of_date IS NULL OR as_of_date < DATE '2024-06-30'
        OR month(as_of_date) NOT IN (6, 12) OR as_of_date <> last_day(as_of_date)
        OR source_prefecture_code IS NULL
        OR NOT regexp_full_match(source_prefecture_code, '(0[1-9]|[1-3][0-9]|4[0-8])')
        OR prefecture_code IS DISTINCT FROM nullif(source_prefecture_code, '48')
        OR area_code IS DISTINCT FROM prefecture_code || '000'
        OR prefecture IS NULL OR (source_prefecture_code = '48') <> (prefecture = '未定・不詳')
        OR nationality_code IS NULL OR nationality_name IS NULL
        OR region_code IS NULL OR region_code <> left(nationality_code, 2)
        OR residence_status_code IS NULL OR residence_status_name IS NULL
        OR sex_code IS NULL OR sex IS NULL OR age_group IS NULL
        OR age IS NULL OR age NOT BETWEEN 0 AND 80
        OR NOT EXISTS (SELECT 1 FROM files WHERE files.sha256 = residents.source_sha256)
    GROUP BY as_of_date

    UNION ALL
    SELECT '出典台帳の重複', NULL::DATE
    FROM files
    GROUP BY source_url, sha256
    HAVING count(*) > 1

    UNION ALL
    SELECT '出典台帳のみ存在', NULL::DATE
    WHERE EXISTS (SELECT 1 FROM files) AND NOT EXISTS (SELECT 1 FROM periods)
)
SELECT * FROM failures

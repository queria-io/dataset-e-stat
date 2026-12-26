-- 公表予定の行が、日付の形と範囲の決まりに合うことを検証する。結果が0行ならテスト成功。
SELECT *
FROM {{ ref('catalog_release_schedule') }}
WHERE release_from > release_to
    OR (date_precision = 'day') <> (release_date IS NOT NULL)
    OR (release_time IS NOT NULL AND (release_date IS NULL OR NOT regexp_full_match(release_time, '[0-2][0-9]:[0-5][0-9]')))
    OR stat_name = '' OR organization_name = ''

-- 産業別の統計で使う平成25年改定の中分類と細分類。元のコードは文字列で保つ。
WITH entries AS (
    SELECT code, name, level, count(*) OVER (PARTITION BY name) AS name_count
    FROM {{ ref('code_industries') }}
    WHERE revision = 2013 AND level IN ('middle', 'detail')
)
SELECT
    e.code AS id,
    CASE WHEN e.level = 'detail' AND e.name_count > 1 THEN
        e.name || '（' || CASE WHEN p.name = e.name THEN '細分類' ELSE p.name END || '）'
    ELSE e.name END AS title
FROM entries AS e
LEFT JOIN entries AS p ON p.level = 'middle' AND p.code = left(e.code, 2)

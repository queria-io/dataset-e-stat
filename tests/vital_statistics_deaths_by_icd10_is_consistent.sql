-- vital_statistics.deaths_by_icd10_code_annual の整合を検証する。結果が0行ならテスト成功。
--
-- 傷害の性質（第19章、S・T）は外因（第20章、V〜Y）と同じ死亡を別の見方で数えたものなので除く。
-- 残りの章・3桁分類のどちらを足しても、その年の総数に一致する。4桁分類は、それを持つ3桁分類ごとに
-- 足すと3桁分類に一致する。改正のあった年に行を取り違えると、この和が崩れる。

WITH mart AS (
    SELECT * FROM {{ ref('vital_statistics_deaths_by_icd10_code_annual') }}
),

totals AS (
    SELECT year, deaths FROM mart WHERE level = 'total'
)

SELECT '年・階層・コードが一意でない' AS violation, year || ' ' || level || ' ' || coalesce(icd10_code, 'NULL') AS detail
FROM mart GROUP BY year, level, icd10_code HAVING count(*) > 1

UNION ALL

SELECT 'コードか名称が無い', year || ' ' || level || ' ' || coalesce(cause_name, '') FROM mart
WHERE coalesce(icd10_code, '') = '' OR coalesce(cause_name, '') = ''

UNION ALL

SELECT '総数の無い年がある', CAST(year AS VARCHAR)
FROM mart GROUP BY year HAVING count(*) FILTER (WHERE level = 'total' AND deaths > 1000000) <> 1

UNION ALL

SELECT '年が連続しない', min(year) || '-' || max(year) FROM totals HAVING count(*) <> max(year) - min(year) + 1

UNION ALL

SELECT '和が総数に一致しない', m.year || ' ' || m.level || ' ' || sum(m.deaths)
FROM mart AS m WHERE m.level IN ('chapter', 'category') AND m.chapter_code <> 'XIX'
GROUP BY m.year, m.level
HAVING sum(m.deaths) <> (SELECT max(t.deaths) FROM totals AS t WHERE t.year = m.year)

UNION ALL

SELECT '4桁分類の和が3桁分類に一致しない', s.year || ' ' || s.category_code
FROM mart AS s JOIN mart AS c ON c.year = s.year AND c.level = 'category' AND c.icd10_code = s.category_code
WHERE s.level = 'subcategory'
GROUP BY s.year, s.category_code
HAVING sum(s.deaths) <> max(c.deaths)

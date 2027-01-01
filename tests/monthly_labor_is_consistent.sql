-- monthly_labor の 2 つのテーブルが、原典の構造どおりに読めていることを検証する。結果が0行ならテスト成功。
--
-- 1. キーが重複せず、実数は1960年1月、指数は1952年1月から月の抜けが無く、最新の月がそろう
-- 2. 実数の内訳の和: 現金給与総額 = きまって支給する給与 + 特別給与、きまって支給する給与 = 所定内給与 + 所定外給与、
--    総実労働時間 = 所定内 + 所定外。賃金は一致し、労働時間は古い月の丸めで 0.8 時間までずれる。
--    1971年2月の調査産業計・100〜499人の 1 行だけは、原典の現金給与総額が内訳の和と合わない
-- 3. 労働者数: 一般 + パートタイム = 就業形態計、5人以上 = 4つの規模の和（1990年から）、
--    大分類の和 = 調査産業計（2010年から、鉱業の行が無い500人以上を除く）。1 人単位で一致する
-- 4. 指数は、基準年の平均が100。入職率・離職率・パートタイム労働者比率が、実数から計算した値と合う（2010年から）。
--    実数と指数の列の取り違えに気付く
-- 5. 前年同月比は、指数から計算した値とほぼ合う（労働者数の更新がある2012・2024年などと、丸めの影響が大きい
--    小さな指数を除く）。許容は0.3、消費者物価指数の丸めも入る実質賃金は0.4（実測の最大は0.33）。指数の行と前年同月比の行の取り違えに気付く
-- 6. 指数の行と列の欠落: 前年同月比だけの行が原典に無い（stg の結合で消えない）。2010年以降の5人以上・30人以上の
--    実数の行に指数の行がある。当月と前年同月の両方に指数があれば前年同月比も空でない。入職率・離職率は原典に
--    欠けのある1999年以前を、所定外労働時間は前年同月の指数が小さいと原典が空欄にするので全期間を除く
-- 7. 所定外の給与と労働時間が 0 なのはパートタイム労働者だけ（ほかの就業形態の空欄は欠測）

WITH e AS (
    SELECT *, make_date(year, month, 1) AS d
    FROM {{ ref('monthly_labor_earnings_and_hours_by_industry_monthly') }}
),

i AS (
    SELECT *, make_date(year, month, 1) AS d
    FROM {{ ref('monthly_labor_earnings_and_hours_indexes_by_industry_monthly') }}
),

keys AS (
    SELECT 'earnings' AS t, d, industry_code, establishment_size_code, employment_type_code FROM e
    UNION ALL
    SELECT 'indexes', d, industry_code, establishment_size_code, employment_type_code FROM i
),

months AS (
    SELECT t, min(d) AS first_month, max(d) AS last_month, count(DISTINCT d) AS n,
        date_diff('month', min(d), max(d)) + 1 AS expected
    FROM keys
    GROUP BY t
),

by_type AS (
    SELECT d, industry_code, establishment_size_code,
        sum(employees_at_month_end) FILTER (WHERE employment_type_code IN ('1', '2')) AS parts,
        max(employees_at_month_end) FILTER (WHERE employment_type_code = '0') AS total,
        max(part_time_employees_at_month_end) FILTER (WHERE employment_type_code = '0') AS part_time_total,
        max(employees_at_month_end) FILTER (WHERE employment_type_code = '2') AS part_time,
        count(employees_at_month_end) AS n
    FROM e
    GROUP BY ALL
),

by_size AS (
    SELECT d, industry_code, employment_type_code,
        sum(employees_at_month_end) FILTER (WHERE establishment_size_code IN ('4', '5', '7', '9')) AS parts,
        max(employees_at_month_end) FILTER (WHERE establishment_size_code = 'T') AS total,
        count(employees_at_month_end) AS n
    FROM e
    GROUP BY ALL
),

by_section AS (
    SELECT d, establishment_size_code, employment_type_code,
        sum(employees_at_month_end) FILTER (WHERE industry_level = 'section') AS parts,
        max(employees_at_month_end) FILTER (WHERE industry_level = 'total') AS total,
        count(*) FILTER (WHERE industry_level = 'section') AS n
    FROM e
    WHERE year >= 2010 AND establishment_size_code <> '4'
    GROUP BY ALL
),

yoy AS (
    SELECT c.*,
        (c.total_cash_earnings_index / p.total_cash_earnings_index - 1) * 100 AS earnings_expected,
        (c.total_hours_worked_index / p.total_hours_worked_index - 1) * 100 AS hours_expected,
        (c.real_total_cash_earnings_index / p.real_total_cash_earnings_index - 1) * 100 AS real_expected
    FROM i AS c
    JOIN i AS p
        ON p.d = c.d - INTERVAL 1 YEAR
        AND p.industry_code = c.industry_code
        AND p.establishment_size_code = c.establishment_size_code
        AND p.employment_type_code = c.employment_type_code
    WHERE c.industry_code = 'TL' AND c.employment_type_code = '0'
        AND (c.year BETWEEN 2005 AND 2011 OR c.year IN (2014, 2016, 2017, 2019, 2021, 2023, 2025))
)

SELECT 'duplicate keys' AS check_name, count(*)::VARCHAR AS actual, '0' AS expected
FROM (SELECT 1 FROM keys GROUP BY t, d, industry_code, establishment_size_code, employment_type_code HAVING count(*) > 1)
HAVING count(*) > 0

UNION ALL
SELECT 'months ' || t, n || ' from ' || first_month, expected::VARCHAR
FROM months
WHERE n <> expected OR first_month <> CASE t WHEN 'earnings' THEN DATE '1960-01-01' ELSE DATE '1952-01-01' END

UNION ALL
SELECT 'latest month', string_agg(t || ' ' || last_month, ', '), 'same'
FROM months HAVING count(DISTINCT last_month) <> 1 OR count(*) <> 2

UNION ALL
SELECT 'earnings parts ' || d || ' ' || industry_code || ' ' || establishment_size_code,
    contractual_cash_earnings_yen || ' + ' || special_cash_earnings_yen, total_cash_earnings_yen::VARCHAR
FROM e
WHERE abs(contractual_cash_earnings_yen + special_cash_earnings_yen - total_cash_earnings_yen) > 0
    AND NOT (d = DATE '1971-02-01' AND industry_code = 'TL' AND establishment_size_code = '5')

UNION ALL
SELECT 'scheduled parts ' || d || ' ' || industry_code,
    scheduled_cash_earnings_yen || ' + ' || non_scheduled_cash_earnings_yen, contractual_cash_earnings_yen::VARCHAR
FROM e
WHERE scheduled_cash_earnings_yen + non_scheduled_cash_earnings_yen <> contractual_cash_earnings_yen

UNION ALL
SELECT 'hours parts ' || d || ' ' || industry_code,
    scheduled_hours_worked || ' + ' || non_scheduled_hours_worked, total_hours_worked::VARCHAR
FROM e
WHERE abs(scheduled_hours_worked + non_scheduled_hours_worked - total_hours_worked) > CASE WHEN year < 1971 THEN 0.85 ELSE 0.05 END

UNION ALL
SELECT 'values missing since 2010 ' || d || ' ' || industry_code, 'NULL', 'value'
FROM e
WHERE year >= 2010
    AND (total_cash_earnings_yen + scheduled_cash_earnings_yen + non_scheduled_cash_earnings_yen + special_cash_earnings_yen
        + non_scheduled_hours_worked + days_worked + employees_at_month_end + employees_at_previous_month_end) IS NULL

UNION ALL
SELECT 'employment types ' || d || ' ' || industry_code || ' ' || establishment_size_code, parts::VARCHAR, total::VARCHAR
FROM by_type
WHERE n = 3 AND (parts IS DISTINCT FROM total OR part_time_total IS DISTINCT FROM part_time)

UNION ALL
SELECT 'sizes ' || d || ' ' || industry_code || ' ' || employment_type_code, parts::VARCHAR, total::VARCHAR
FROM by_size
WHERE n = 6 AND parts IS DISTINCT FROM total

UNION ALL
SELECT 'sections ' || d || ' ' || establishment_size_code, n || ': ' || parts, '16: ' || total
FROM by_section
WHERE n <> 16 OR parts IS DISTINCT FROM total

UNION ALL
SELECT 'base year', count(*)::VARCHAR, 'one year or more with the average 100'
FROM (
    SELECT year FROM i
    WHERE industry_code = 'TL' AND employment_type_code = '0' AND establishment_size_code = 'T' AND year % 5 = 0
    GROUP BY year
    HAVING count(*) = 12 AND abs(avg(total_cash_earnings_index) - 100) < 0.1
        AND abs(avg(total_hours_worked_index) - 100) < 0.1 AND abs(avg(regular_employment_index) - 100) < 0.1
)
HAVING count(*) = 0

UNION ALL
SELECT 'rates ' || d || ' ' || i.industry_code || ' ' || i.establishment_size_code,
    i.accession_rate_percent || ' / ' || i.separation_rate_percent || ' / ' || i.part_time_ratio_percent,
    round(100.0 * e.employees_added / e.employees_at_previous_month_end, 2) || ' / '
        || round(100.0 * e.employees_removed / e.employees_at_previous_month_end, 2) || ' / '
        || round(100.0 * e.part_time_employees_at_month_end / e.employees_at_month_end, 2)
FROM i
JOIN e USING (d, industry_code, establishment_size_code, employment_type_code)
WHERE i.year >= 2010 AND employment_type_code = '0'
    AND (abs(i.accession_rate_percent - 100.0 * e.employees_added / e.employees_at_previous_month_end) > 0.011
        OR abs(i.separation_rate_percent - 100.0 * e.employees_removed / e.employees_at_previous_month_end) > 0.011
        OR NOT coalesce(abs(i.part_time_ratio_percent - 100.0 * e.part_time_employees_at_month_end / e.employees_at_month_end) <= 0.011, false))

UNION ALL
SELECT 'index without actual ' || d || ' ' || industry_code, 'index only', 'both'
FROM i ANTI JOIN e USING (d, industry_code, establishment_size_code, employment_type_code)
WHERE i.year >= 2010

UNION ALL
SELECT 'change without index ' || year || '-' || month || ' ' || industry_code, 'change only', 'both'
FROM {{ ref('raw_monthly_labor_indexes') }}
GROUP BY year, month, industry_code, establishment_size_code, employment_type_code
HAVING count(*) FILTER (WHERE row_type = '指数') <> 1

UNION ALL
SELECT 'actual without index ' || d || ' ' || industry_code, 'actual only', 'both'
FROM e ANTI JOIN i USING (d, industry_code, establishment_size_code, employment_type_code)
WHERE e.year >= 2010 AND e.establishment_size_code IN ('T', '0')

UNION ALL
SELECT 'index missing since 2010 ' || d || ' ' || industry_code, 'NULL', 'value'
FROM i
WHERE year >= 2010
    AND (total_cash_earnings_index + contractual_cash_earnings_index + scheduled_cash_earnings_index + total_hours_worked_index
        + scheduled_hours_worked_index + non_scheduled_hours_worked_index + regular_employment_index) IS NULL

UNION ALL
SELECT 'yoy missing ' || c.d || ' ' || c.industry_code || ' ' || c.establishment_size_code, 'NULL', 'value'
FROM i AS c
JOIN i AS p
    ON p.d = c.d - INTERVAL 1 YEAR
    AND p.industry_code = c.industry_code
    AND p.establishment_size_code = c.establishment_size_code
    AND p.employment_type_code = c.employment_type_code
WHERE (c.total_cash_earnings_index + p.total_cash_earnings_index IS NOT NULL AND c.total_cash_earnings_yoy_percent IS NULL)
    OR (c.contractual_cash_earnings_index + p.contractual_cash_earnings_index IS NOT NULL AND c.contractual_cash_earnings_yoy_percent IS NULL)
    OR (c.scheduled_cash_earnings_index + p.scheduled_cash_earnings_index IS NOT NULL AND c.scheduled_cash_earnings_yoy_percent IS NULL)
    OR (c.real_total_cash_earnings_index + p.real_total_cash_earnings_index IS NOT NULL AND c.real_total_cash_earnings_yoy_percent IS NULL)
    OR (c.real_contractual_cash_earnings_index + p.real_contractual_cash_earnings_index IS NOT NULL AND c.real_contractual_cash_earnings_yoy_percent IS NULL)
    OR (c.total_hours_worked_index + p.total_hours_worked_index IS NOT NULL AND c.total_hours_worked_yoy_percent IS NULL)
    OR (c.scheduled_hours_worked_index + p.scheduled_hours_worked_index IS NOT NULL AND c.scheduled_hours_worked_yoy_percent IS NULL)
    OR (c.regular_employment_index + p.regular_employment_index IS NOT NULL AND c.regular_employment_yoy_percent IS NULL)
    OR (c.part_time_ratio_percent + p.part_time_ratio_percent IS NOT NULL AND c.part_time_ratio_yoy_points IS NULL)
    OR (c.year >= 2000 AND (c.accession_rate_yoy_points IS NULL OR c.separation_rate_yoy_points IS NULL))

UNION ALL
SELECT 'zero non-scheduled ' || d || ' ' || industry_code || ' ' || establishment_size_code, '0', 'NULL'
FROM e
WHERE employment_type_code <> '2' AND (non_scheduled_cash_earnings_yen = 0 OR non_scheduled_hours_worked = 0)

UNION ALL
SELECT 'yoy ' || d || ' ' || establishment_size_code,
    total_cash_earnings_yoy_percent || ' / ' || total_hours_worked_yoy_percent || ' / ' || real_total_cash_earnings_yoy_percent,
    round(earnings_expected, 1) || ' / ' || round(hours_expected, 1) || ' / ' || round(real_expected, 1)
FROM yoy
WHERE NOT coalesce(
    abs(total_cash_earnings_yoy_percent - earnings_expected) <= 0.3
    AND abs(total_hours_worked_yoy_percent - hours_expected) <= 0.3
    AND abs(real_total_cash_earnings_yoy_percent - real_expected) <= 0.4, false)

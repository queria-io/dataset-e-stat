WITH sales AS (
    SELECT * FROM {{ ref('service_industry_sales_by_industry_monthly') }}
),
months AS (
    SELECT month_start
    FROM sales
    GROUP BY month_start
    -- 原典は合計・内訳を含む48区分。速報と確報が同じ月に残っていないことも確認する。
    HAVING COUNT(*) <> 48
        OR COUNT(DISTINCT industry_code) <> 48
        OR COUNT(DISTINCT time) <> 1
        OR COUNT(sales_million_yen) FILTER (WHERE industry_code IN ('00000', '01000')) <> 2
),
coverage AS (
    SELECT MIN(month_start) AS first_month, MAX(month_start) AS last_month,
        COUNT(DISTINCT month_start) AS month_count
    FROM sales
)

SELECT 'month coverage' AS check_name, CAST(first_month AS VARCHAR) AS period, NULL AS industry_code
FROM coverage
WHERE first_month IS DISTINCT FROM DATE '2025-01-01'
    OR month_count <> DATE_DIFF('month', first_month, last_month) + 1

UNION ALL
SELECT 'monthly grain', CAST(month_start AS VARCHAR), NULL
FROM months

UNION ALL
SELECT 'source code or unit', time, cat01
FROM {{ ref('raw_service_industry_sales_monthly') }}
WHERE tab IS DISTINCT FROM '001' OR area IS DISTINCT FROM '00000' OR unit IS DISTINCT FROM '百万円'
    OR NOT COALESCE(REGEXP_FULL_MATCH(time, '[0-9]{4}(00|90)(0[1-9]|1[0-2])[0-9]{2}'), FALSE)
    OR SUBSTR(time, 7, 2) <> RIGHT(time, 2) OR LEFT(time, 4) < '2025'
    OR value < 0 OR value <> TRUNC(value) OR NOT ISFINITE(value)

UNION ALL
SELECT 'industry hierarchy', CAST(child.month_start AS VARCHAR), child.industry_code
FROM sales AS child
LEFT JOIN sales AS parent ON child.month_start = parent.month_start
    AND child.parent_industry_code = parent.industry_code
WHERE child.industry_name IS NULL OR child.industry_name = ''
    OR child.industry_level IS NULL OR child.industry_level NOT BETWEEN 1 AND 5
    OR (child.industry_code = '00000' AND (child.industry_level <> 1 OR child.parent_industry_code IS NOT NULL))
    OR (child.industry_code <> '00000' AND child.industry_level - 1 IS DISTINCT FROM parent.industry_level)

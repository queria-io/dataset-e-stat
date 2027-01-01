{# 指数の行と前年同月比の行を横に並べる。前年同月比の行だけがある組み合わせは無い（tests/monthly_labor_is_consistent.sql で確かめる）。
   「前年同月比」の単位は、出勤日数が日、パートタイム労働者比率・入職率・離職率がポイント、ほかは % #}
WITH raw AS (
    SELECT * FROM {{ ref('raw_monthly_labor_indexes') }}
)

SELECT
    i.year,
    i.month,
    i.industry_code,
    i.industry,
    i.industry_level,
    i.establishment_size_code,
    i.establishment_size,
    i.employment_type_code,
    i.employment_type,
    i.total_cash_earnings AS total_cash_earnings_index,
    c.total_cash_earnings AS total_cash_earnings_yoy_percent,
    i.contractual_cash_earnings AS contractual_cash_earnings_index,
    c.contractual_cash_earnings AS contractual_cash_earnings_yoy_percent,
    i.scheduled_cash_earnings AS scheduled_cash_earnings_index,
    c.scheduled_cash_earnings AS scheduled_cash_earnings_yoy_percent,
    c.non_scheduled_cash_earnings AS non_scheduled_cash_earnings_yoy_percent,
    c.special_cash_earnings AS special_cash_earnings_yoy_percent,
    i.real_total_cash_earnings AS real_total_cash_earnings_index,
    c.real_total_cash_earnings AS real_total_cash_earnings_yoy_percent,
    i.real_contractual_cash_earnings AS real_contractual_cash_earnings_index,
    c.real_contractual_cash_earnings AS real_contractual_cash_earnings_yoy_percent,
    i.total_hours_worked AS total_hours_worked_index,
    c.total_hours_worked AS total_hours_worked_yoy_percent,
    i.scheduled_hours_worked AS scheduled_hours_worked_index,
    c.scheduled_hours_worked AS scheduled_hours_worked_yoy_percent,
    i.non_scheduled_hours_worked AS non_scheduled_hours_worked_index,
    c.non_scheduled_hours_worked AS non_scheduled_hours_worked_yoy_percent,
    c.days_worked AS days_worked_yoy_days,
    i.regular_employment AS regular_employment_index,
    c.regular_employment AS regular_employment_yoy_percent,
    i.part_time_ratio AS part_time_ratio_percent,
    c.part_time_ratio AS part_time_ratio_yoy_points,
    i.accession_rate AS accession_rate_percent,
    c.accession_rate AS accession_rate_yoy_points,
    i.separation_rate AS separation_rate_percent,
    c.separation_rate AS separation_rate_yoy_points,
    i.source_sha256
FROM raw AS i
LEFT JOIN raw AS c
    ON c.row_type = '伸び率、日数差、ポイント差'
    AND c.year = i.year
    AND c.month = i.month
    AND c.industry_code = i.industry_code
    AND c.establishment_size_code = i.establishment_size_code
    AND c.employment_type_code = i.employment_type_code
WHERE i.row_type = '指数'

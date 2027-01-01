{# 原典は 0 円・0 時間の内訳を空欄にすることがある。内訳を引く前と後の額が同じなら 0 にする。
   額が違う空欄は、原典に値が無いので NULL のままにする。
   所定外の給与と労働時間を 0 にするのはパートタイム労働者だけ。ほかの就業形態で同じ額の行は 7 行あり（1961年2月の
   建設業と電気・ガス業、1986年6月の非鉄金属製造業）、同じ月のほかの値から見て 0 ではなく原典の欠測なので NULL にする。 #}
SELECT
    year,
    month,
    industry_code,
    industry,
    industry_level,
    establishment_size_code,
    establishment_size,
    employment_type_code,
    employment_type,
    total_cash_earnings::INTEGER AS total_cash_earnings_yen,
    contractual_cash_earnings::INTEGER AS contractual_cash_earnings_yen,
    scheduled_cash_earnings::INTEGER AS scheduled_cash_earnings_yen,
    CASE
        WHEN employment_type_code = '2' AND non_scheduled_cash_earnings IS NULL
            AND contractual_cash_earnings = scheduled_cash_earnings THEN 0
        ELSE non_scheduled_cash_earnings
    END::INTEGER AS non_scheduled_cash_earnings_yen,
    CASE
        WHEN special_cash_earnings IS NULL AND total_cash_earnings = contractual_cash_earnings THEN 0
        ELSE special_cash_earnings
    END::INTEGER AS special_cash_earnings_yen,
    total_hours_worked,
    scheduled_hours_worked,
    CASE
        WHEN employment_type_code = '2' AND non_scheduled_hours_worked IS NULL
            AND total_hours_worked = scheduled_hours_worked THEN 0
        ELSE non_scheduled_hours_worked
    END::DOUBLE AS non_scheduled_hours_worked,
    days_worked,
    employees_at_previous_month_end::INTEGER AS employees_at_previous_month_end,
    employees_added::INTEGER AS employees_added,
    employees_removed::INTEGER AS employees_removed,
    employees_at_month_end::INTEGER AS employees_at_month_end,
    part_time_employees_at_month_end::INTEGER AS part_time_employees_at_month_end,
    source_sha256
FROM {{ ref('raw_monthly_labor_earnings_and_hours') }}

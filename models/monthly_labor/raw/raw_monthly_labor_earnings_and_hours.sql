{# 毎月勤労統計調査 長期時系列表の実数（月次）。main.py の build_monthly_labor が毎回
   e-Stat の CSV から取り直して data/monthly_labor/earnings_and_hours.parquet に書く。 #}
SELECT * EXCLUDE (row_type)
FROM read_parquet('data/monthly_labor/earnings_and_hours.parquet')

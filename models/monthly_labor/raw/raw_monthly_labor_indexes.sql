{# 毎月勤労統計調査 長期時系列表の指数と前年同月比（月次）。row_type が「指数」の行と
   「伸び率、日数差、ポイント差」の行に分かれている。 #}
SELECT *
FROM read_parquet('data/monthly_labor/indexes.parquet')

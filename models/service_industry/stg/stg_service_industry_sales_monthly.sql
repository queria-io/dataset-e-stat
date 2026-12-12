{# 時間軸コードは YYYY00MMMM（確報）または YYYY90MMMM（速報）。
   確報でコードが変わるので、月はコードから暦日にそろえる。 #}
SELECT
    cat01 AS industry_code,
    cat01_metadata->>'$.name' AS industry_name,
    CAST(cat01_metadata->>'$.level' AS INTEGER) AS industry_level,
    NULLIF(cat01_metadata->>'$.parent_code', '') AS parent_industry_code,
    time,
    MAKE_DATE(CAST(LEFT(time, 4) AS INTEGER), CAST(RIGHT(time, 2) AS INTEGER), 1) AS month_start,
    SUBSTR(time, 5, 2) = '90' AS is_preliminary,
    CAST(value AS BIGINT) AS sales_million_yen
FROM {{ ref('raw_service_industry_sales_monthly') }}
WHERE tab = '001' AND area = '00000' AND LEFT(time, 4) >= '2025'

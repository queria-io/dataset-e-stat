{# 世帯主の年齢階級別の品目別支出金額。全国の年次だけなので月次と積まない。

   cat03 の年齢階級は 10 歳刻み（29歳以下〜70歳以上）と、5 歳ずらした 10 歳刻み
   （25～34歳〜55～64歳）、65歳以上が並ぶ。範囲が重なるので age_lower / age_upper を付け、
   使う側がどちらかの刻みで絞れるようにする。上限は含む（29歳以下は upper=29）。 #}
WITH base AS (
    SELECT
        cat01,
        cat01_metadata->>'$.name' AS item_name,
        TRY_CAST(cat01_metadata->>'$.level' AS INTEGER) AS item_level,
        cat01_metadata->>'$.parent_code' AS item_parent,
        cat02,
        cat02_metadata->>'$.name' AS household_type,
        cat03 AS age_class_code,
        cat03_metadata->>'$.name' AS age_class,
        area,
        area_metadata->>'$.name' AS area_name,
        time,
        time_metadata->>'$.name' AS time_name,
        TRY_CAST(substr(time, 1, 4) AS INTEGER) AS year,
        unit,
        TRY_CAST(value AS DOUBLE) AS value
    FROM {{ ref('raw_household_expenditure_age_annual') }}
)

SELECT
    *,
    CASE
        WHEN age_class = '平均' THEN NULL
        WHEN age_class LIKE '%歳以下' THEN NULL
        ELSE TRY_CAST(regexp_extract(age_class, '^(\d+)', 1) AS INTEGER)
    END AS age_lower,
    CASE
        WHEN age_class = '平均' THEN NULL
        WHEN age_class LIKE '%歳以上' THEN NULL
        ELSE TRY_CAST(regexp_extract(age_class, '(\d+)歳', 1) AS INTEGER)
    END AS age_upper
FROM base

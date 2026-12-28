{# 令和7年国勢調査 移動人口の男女・年齢等集計 第1表「男女、年齢(5歳階級)、5年前の常住地・
   現住地別人口」(統計表 0004069856)。cat01=男女(0/1/2)、cat02=年齢(00 総数、01〜20 の5歳階級、
   21 年齢不詳、R1〜R7 の再掲)、cat03=5年前の常住地・現住地(0 で始まるのが今の常住者とその内訳、
   1 で始まるのが5年前の常住者とその内訳、R を含むのは再掲)。総数と再掲は mart で落とす。 #}
SELECT
    area,
    area_metadata->>'$.name' AS area_name,
    {{ e_stat_municipality_area_level('area_metadata') }} AS area_level,
    area_metadata->>'$.parent_code' AS parent_area,
    cat01 AS sex_code,
    cat01_metadata->>'$.name' AS sex,
    cat02 AS age_code,
    cat02_metadata->>'$.name' AS age_class,
    cat03 AS residence_code,
    cat03_metadata->>'$.name' AS residence,
    TRY_CAST(value AS BIGINT) AS value
FROM {{ ref('raw_census_2025_previous_residence_age') }}

{# 令和7年国勢調査 移動人口の男女・年齢等集計 第8-1表「男女、居住期間、5年前の常住地別人口」
   (統計表 0004069850)。cat01=男女(0/1/2)、cat02=居住期間(0 総数、1〜7)、cat03=5年前の常住地。
   cat03 は第1表の 0 側と同じ区分で、コードの桁だけが違う(現住所は第1表が 001、この表が 01)。
   第1表のコードにそろえる。 #}
SELECT
    area,
    area_metadata->>'$.name' AS area_name,
    {{ e_stat_municipality_area_level('area_metadata') }} AS area_level,
    area_metadata->>'$.parent_code' AS parent_area,
    cat01 AS sex_code,
    cat01_metadata->>'$.name' AS sex,
    cat02 AS residence_duration_code,
    cat02_metadata->>'$.name' AS residence_duration,
    CASE WHEN cat03 = '0' THEN '0' ELSE '0' || cat03 END AS residence_code,
    cat03_metadata->>'$.name' AS residence,
    TRY_CAST(value AS BIGINT) AS value
FROM {{ ref('raw_census_2025_residence_duration') }}

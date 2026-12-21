{# 平成27年国勢調査 小地域(町丁・字等)の年齢別人口。表の形は令和2年 (stg_census_small_area_age) と同じ。
   area は平成27年の町丁・字等のコードで、令和2年の境界データ small_area の key_code とは
   境界やコードが変わった地域で一致しない。 #}
SELECT
    cat01,
    cat01_metadata->>'$.name' AS age_class,
    cat02,
    cat02_metadata->>'$.name' AS secrecy,
    area,
    area_metadata->>'$.name' AS area_name,
    unit,
    TRY_CAST(value AS DOUBLE) AS value
FROM {{ ref('raw_census_small_area_age_2015') }}
ORDER BY area, cat01, cat02

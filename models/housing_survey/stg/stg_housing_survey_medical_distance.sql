{# 主世帯数 (tab=13-2023) を、地域の粒度と各軸の名前を付けて取り出す。

   地域は全国・都道府県・21大都市 (政令指定都市と東京都特別区部) だけ。level の振り方はほかの
   住宅・土地統計調査の表と同じで、e_stat_economic_census_area_level で分ける。
   世帯の型は 0 総数の下に世帯人員 (1〜6)、その下に内訳 (11、111 など) が同じ列に並ぶ。
   距離は 0 総数、1 250m未満、2 250〜500m未満、3 500〜1,000m未満、4 1,000m以上。 #}
SELECT
    area,
    area_metadata->>'$.name' AS area_name,
    {{ e_stat_economic_census_area_level('area', 'area_metadata') }} AS area_level,
    area_metadata->>'$.parent_code' AS parent_area,
    cat01 AS household_type_code,
    cat01_metadata->>'$.name' AS household_type,
    cat02 AS distance_code,
    cat02_metadata->>'$.name' AS distance,
    TRY_CAST(value AS DOUBLE) AS households
FROM {{ ref('raw_housing_survey_medical_distance') }}
WHERE tab = '13-2023'

{# 令和5年住宅・土地統計調査 世帯の型(34区分)・最寄りの医療機関までの距離(4区分)別主世帯数 (0004025594)。
   tab=表章項目 (主世帯数 13-2023)、cat01=世帯の型、cat02=最寄りの医療機関までの距離。 #}
SELECT
    tab, cat01, cat02, area, time, unit, value,
    cat01_metadata, cat02_metadata, area_metadata
FROM {{ source('estat_source', 'housing_survey_medical_distance') }}

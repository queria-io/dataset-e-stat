{# 令和6年国民生活基礎調査 所得 年次推移 第1表 平均所得金額－平均世帯人員－平均有業人員，年次別 (0002137112)。
   cat01=所得の年（001 1985年 〜 039 2023年）、cat02=表章項目（001〜009）、time=調査年（2024年）。
   地域の軸は無く、全国の値だけ。原典の「…」（2019年の所得。2020年は調査をしていない）は raw の時点で NULL になる。 #}
SELECT
    cat01, cat02, time, value,
    cat01_metadata, cat02_metadata, time_metadata
FROM {{ source('estat_source', 'livelihood_survey_average_income') }}

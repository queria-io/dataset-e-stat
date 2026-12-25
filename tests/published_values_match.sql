-- 表の値が、統計を作成した機関の公表値と一致することを検証する。結果が0行ならテスト成功。
--
-- 1行が1つの公表値。source_url はその値が載っている公表資料、expected は資料の値、
-- actual は表から同じ条件で読んだ値。値が違う行と、表に行が無い (actual が NULL) 行を返す。
-- 公表値を足すときは、資料で値を確かめてから行を足す。

WITH census_2020 AS (
    SELECT * FROM {{ ref('census_population_and_households_by_city_2020') }}
    WHERE area_level = 'national'
),

population_estimates AS (
    SELECT * FROM {{ ref('population_estimates_population_by_prefecture_annual') }}
    WHERE area_level = 'national' AND sex_code = '000'
),

published (label, source_url, expected, actual) AS (
    VALUES
    (
        '令和2年国勢調査 人口',
        'https://www.stat.go.jp/data/kokusei/2020/kekka/pdf/outline_01.pdf',
        126146099,
        (SELECT population FROM census_2020)
    ),
    (
        '令和2年国勢調査 人口（男）',
        'https://www.stat.go.jp/data/kokusei/2020/kekka/pdf/outline_01.pdf',
        61349581,
        (SELECT population_male FROM census_2020)
    ),
    (
        '令和2年国勢調査 人口（女）',
        'https://www.stat.go.jp/data/kokusei/2020/kekka/pdf/outline_01.pdf',
        64796518,
        (SELECT population_female FROM census_2020)
    ),
    (
        '令和2年国勢調査 世帯数',
        'https://www.stat.go.jp/data/kokusei/2020/kekka/pdf/outline_01.pdf',
        55830154,
        (SELECT households FROM census_2020)
    ),
    (
        '人口推計 2023年10月1日現在 総人口（千人）',
        'https://www.stat.go.jp/data/jinsui/2023np/index.html',
        124352,
        (SELECT population FROM population_estimates WHERE year = 2023 AND population_type_code = '001')
    ),
    (
        '人口推計 2023年10月1日現在 日本人人口（千人）',
        'https://www.stat.go.jp/data/jinsui/2023np/index.html',
        121193,
        (SELECT population FROM population_estimates WHERE year = 2023 AND population_type_code = '002')
    ),
    (
        '人口推計 2024年10月1日現在 総人口（千人）',
        'https://www.stat.go.jp/data/jinsui/2024np/index.html',
        123802,
        (SELECT population FROM population_estimates WHERE year = 2024 AND population_type_code = '001')
    ),
    (
        '人口推計 2024年10月1日現在 日本人人口（千人）',
        'https://www.stat.go.jp/data/jinsui/2024np/index.html',
        120296,
        (SELECT population FROM population_estimates WHERE year = 2024 AND population_type_code = '002')
    )
)

SELECT label, source_url, expected, actual
FROM published
WHERE actual IS DISTINCT FROM expected

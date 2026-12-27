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

cpi AS (
    SELECT * FROM {{ ref('cpi_price_indexes_by_item') }}
    WHERE tab = '1' AND item_code = '0001' AND area_name = '全国'
),

cpi_2025_base AS (
    SELECT * FROM {{ ref('cpi_price_indexes_by_item_2025_base') }}
    WHERE item_code = '0001' AND area_code = '00000' AND time_name = '2026年11月'
),

resident_registry AS (
    SELECT * FROM {{ ref('resident_registry_population_by_city_annual') }}
    WHERE area_level = 'national'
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
    ),
    (
        '消費者物価指数 2025年平均 総合（2020年=100）',
        'https://www.stat.go.jp/data/cpi/sokuhou/nen/index-z.html',
        111.9,
        (SELECT value FROM cpi WHERE time_name = '2025年')
    ),
    (
        '消費者物価指数 2026年11月 総合（2025年=100）',
        'https://www.stat.go.jp/data/cpi/sokuhou/tsuki/index-z.html',
        103.6,
        (SELECT value FROM cpi_2025_base WHERE tab = '1')
    ),
    (
        '消費者物価指数 2026年11月 総合 前年同月比（%、2025年基準）',
        'https://www.stat.go.jp/data/cpi/sokuhou/tsuki/index-z.html',
        2.5,
        (SELECT value FROM cpi_2025_base WHERE tab = '3')
    ),
    (
        '住民基本台帳人口 令和8年1月1日現在 総計',
        'https://www.soumu.go.jp/main_content/000892926.pdf',
        123767642,
        (SELECT population_total FROM resident_registry
         WHERE reference_date = DATE '2026-01-01' AND resident_kind = 'total')
    ),
    (
        '住民基本台帳人口 令和8年1月1日現在 日本人住民',
        'https://www.soumu.go.jp/main_content/000892926.pdf',
        119736483,
        (SELECT population_total FROM resident_registry
         WHERE reference_date = DATE '2026-01-01' AND resident_kind = 'japanese')
    ),
    (
        '在留外国人統計 2024年6月末 在留外国人数',
        'https://www.moj.go.jp/isa/policies/statistics/toukei_ichiran_touroku.html',
        3588956,
        (SELECT sum(resident_count)
         FROM {{ ref('foreign_residents_residents_by_prefecture_and_status_semiannual') }}
         WHERE as_of_date = DATE '2024-06-30')
    ),
    (
        '在留外国人統計 2024年12月末 在留外国人数',
        'https://www.moj.go.jp/isa/policies/statistics/toukei_ichiran_touroku.html',
        3768977,
        (SELECT sum(resident_count)
         FROM {{ ref('foreign_residents_residents_by_prefecture_and_status_semiannual') }}
         WHERE as_of_date = DATE '2024-12-31')
    ),
    (
        '貿易統計 2024年 輸出総額（千円、確定値）',
        'https://www.customs.go.jp/toukei/info/',
        107087511087,
        (SELECT sum(value_thousand_yen)
         FROM {{ ref('trade_exports_imports_by_commodity_and_country_monthly') }}
         WHERE flow = 'export' AND year = 2024)
    ),
    (
        '全国がん登録 2021年 罹患数 全部位',
        'https://www.mhlw.go.jp/content/10900000/001476689.pdf',
        988900,
        (SELECT sum(new_cases)
         FROM {{ ref('cancer_registry_incidence_by_age_and_prefecture_annual') }}
         WHERE year = 2021 AND area_code = '00000' AND site = '全部位' AND sex = 'total')
    ),
    (
        '全国がん登録 2021年 罹患数 全部位（男）',
        'https://www.mhlw.go.jp/content/10900000/001476689.pdf',
        555918,
        (SELECT sum(new_cases)
         FROM {{ ref('cancer_registry_incidence_by_age_and_prefecture_annual') }}
         WHERE year = 2021 AND area_code = '00000' AND site = '全部位' AND sex = 'male')
    ),
    (
        '全国がん登録 2021年 罹患数 全部位（女）',
        'https://www.mhlw.go.jp/content/10900000/001476689.pdf',
        432982,
        (SELECT sum(new_cases)
         FROM {{ ref('cancer_registry_incidence_by_age_and_prefecture_annual') }}
         WHERE year = 2021 AND area_code = '00000' AND site = '全部位' AND sex = 'female')
    ),
    (
        '全国がん登録 2021年 罹患数 胃',
        'https://www.mhlw.go.jp/content/10900000/001476689.pdf',
        112881,
        (SELECT sum(new_cases)
         FROM {{ ref('cancer_registry_incidence_by_age_and_prefecture_annual') }}
         WHERE year = 2021 AND area_code = '00000' AND site = '胃' AND sex = 'total')
    ),
    (
        '全国がん登録 2021年 罹患数 大腸',
        'https://www.mhlw.go.jp/content/10900000/001476689.pdf',
        154585,
        (SELECT sum(new_cases)
         FROM {{ ref('cancer_registry_incidence_by_age_and_prefecture_annual') }}
         WHERE year = 2021 AND area_code = '00000' AND site = '大腸' AND sex = 'total')
    ),
    (
        '全国がん登録 2021年 罹患数 肺',
        'https://www.mhlw.go.jp/content/10900000/001476689.pdf',
        124531,
        (SELECT sum(new_cases)
         FROM {{ ref('cancer_registry_incidence_by_age_and_prefecture_annual') }}
         WHERE year = 2021 AND area_code = '00000' AND site = '肺' AND sex = 'total')
    )
)

SELECT label, source_url, expected, actual
FROM published
WHERE actual IS DISTINCT FROM expected

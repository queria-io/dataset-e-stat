-- 年齢階級別人口が、同じ調査の人口 (population_by_city_annual) と、性別・住民区分の
-- 内訳どうしで整合することを検証する。結果が0行ならテスト成功。
--
-- 年齢階級の合計は総数と一致しない。年齢不詳の住民は総数にだけ入り、外国人住民の
-- 内訳が非公表の市区町村は年齢階級の値を持たない (総計の区分も非公表分を含まない)。
-- そのため総数とは「年齢階級の合計が総数を超えない」ことだけを見て、列の対応づけの
-- ずれは性別と住民区分の恒等式で検出する。

-- 年齢階級別の地域・性別ごとの合計と、人口の表の同じ行
WITH age_sum AS (
    SELECT
        year, resident_kind, area_level, local_government_code, prefecture, city_and_county, sex,
        SUM(population) AS population,
        COUNT(*) AS age_groups,
        MAX(age_from) AS top_age_from
    FROM {{ ref('resident_registry_population_by_age_and_city_annual') }}
    GROUP BY ALL
),

population AS (
    SELECT
        p.year, p.resident_kind, p.area_level, p.local_government_code, p.prefecture, p.city_and_county,
        s.sex,
        CASE s.sex
            WHEN 'total' THEN p.population_total
            WHEN 'male' THEN p.population_male
            ELSE p.population_female
        END AS population
    FROM {{ ref('resident_registry_population_by_city_annual') }} p
    CROSS JOIN (VALUES ('total'), ('male'), ('female')) s(sex)
    WHERE p.year >= (SELECT MIN(year) FROM {{ ref('resident_registry_population_by_age_and_city_annual') }})
),

-- 団体コードを持つ行はコードで、持たない行 (全国計・東京都の島しょ) は名前で突き合わせる。
-- 浜松市は2024年の区の再編で、人口の表の区名に「（再編後）」が付くため。
matched AS (
    SELECT a.*, p.population AS population_total
    FROM age_sum a
    LEFT JOIN population p
        ON p.year = a.year
        AND p.resident_kind = a.resident_kind
        AND p.area_level = a.area_level
        AND p.sex = a.sex
        AND (
            p.local_government_code = a.local_government_code
            OR (
                a.local_government_code IS NULL
                AND p.local_government_code IS NULL
                AND p.prefecture IS NOT DISTINCT FROM a.prefecture
                AND p.city_and_county IS NOT DISTINCT FROM a.city_and_county
            )
        )
),

cells AS (
    SELECT * FROM {{ ref('resident_registry_population_by_age_and_city_annual') }}
)

-- 人口の表に対応する行が無い
SELECT
    'not_in_population' AS violation,
    year,
    resident_kind,
    COALESCE(local_government_code, city_and_county) AS area,
    sex,
    NULL AS expected,
    NULL AS actual
FROM matched
WHERE population_total IS NULL

UNION ALL

-- 人口の表にある地域が年齢階級別の表に無い。浜松市の再編前の区のように人口が
-- 空の行は年齢階級別の表に載らない
SELECT
    'missing_area',
    p.year,
    p.resident_kind,
    COALESCE(p.local_government_code, p.city_and_county),
    p.sex,
    p.population,
    NULL
FROM population p
WHERE p.population IS NOT NULL
    AND p.year <= (SELECT MAX(year) FROM {{ ref('resident_registry_population_by_age_and_city_annual') }})
    AND NOT EXISTS (
        SELECT 1 FROM matched m
        WHERE m.year = p.year
            AND m.resident_kind = p.resident_kind
            AND m.area_level = p.area_level
            AND m.sex = p.sex
            AND (
                m.local_government_code = p.local_government_code
                OR (m.local_government_code IS NULL AND p.local_government_code IS NULL
                    AND m.prefecture IS NOT DISTINCT FROM p.prefecture
                    AND m.city_and_county IS NOT DISTINCT FROM p.city_and_county)
            )
    )

UNION ALL

-- 年齢階級の合計が総数を超える
SELECT
    'age_sum_exceeds_total',
    year,
    resident_kind,
    COALESCE(local_government_code, city_and_county),
    sex,
    population_total,
    population
FROM matched
WHERE population > population_total

UNION ALL

-- 年齢階級の数と最上位の階級が、2014年までの 0〜4歳から80歳以上の17階級、
-- 2015年からの 0〜4歳から100歳以上の21階級のどちらでもない
SELECT
    'unexpected_age_groups',
    year,
    resident_kind,
    COALESCE(local_government_code, city_and_county),
    sex,
    CASE WHEN year <= 2014 THEN 17 ELSE 21 END,
    age_groups
FROM age_sum
WHERE (age_groups, top_age_from) <> CASE WHEN year <= 2014 THEN (17, 80) ELSE (21, 100) END

UNION ALL

-- 収録年が人口の表の1995年以降と一致しない
SELECT
    'missing_year',
    y,
    NULL,
    NULL,
    NULL,
    NULL,
    NULL
FROM range(
    (SELECT MIN(year) FROM {{ ref('resident_registry_population_by_age_and_city_annual') }}),
    (SELECT MAX(year) + 1 FROM {{ ref('resident_registry_population_by_city_annual') }})
) t(y)
WHERE y NOT IN (SELECT year FROM {{ ref('resident_registry_population_by_age_and_city_annual') }})

UNION ALL

-- 男女計が男と女の和と合わない。2025年から外国人住民の在留カードの性別欄が空欄の
-- 住民は男女計にだけ入るので、その年からは男女計が下回ることだけを見る
SELECT
    'sex_sum',
    year,
    resident_kind,
    COALESCE(local_government_code, city_and_county),
    CAST(age_from AS VARCHAR),
    MAX(population) FILTER (WHERE sex = 'total'),
    SUM(population) FILTER (WHERE sex <> 'total')
FROM cells
GROUP BY year, resident_kind, area_level, local_government_code, prefecture, city_and_county, age_from
HAVING CASE
    WHEN year >= 2025 AND resident_kind <> 'japanese'
        THEN MAX(population) FILTER (WHERE sex = 'total') < SUM(population) FILTER (WHERE sex <> 'total')
    ELSE MAX(population) FILTER (WHERE sex = 'total')
        IS DISTINCT FROM SUM(population) FILTER (WHERE sex <> 'total')
END

UNION ALL

-- 総計が日本人住民と外国人住民の和と合わない (3区分に分かれる2013年以降)。
-- 外国人住民の内訳が非公表の市区町村では、総計は日本人住民だけの値になる
SELECT
    'resident_kind_sum',
    year,
    'total',
    COALESCE(local_government_code, city_and_county),
    sex || '/' || CAST(age_from AS VARCHAR),
    MAX(population) FILTER (WHERE resident_kind = 'total'),
    SUM(COALESCE(population, 0)) FILTER (WHERE resident_kind <> 'total')
FROM cells
WHERE year >= 2013
GROUP BY year, area_level, local_government_code, prefecture, city_and_county, sex, age_from
HAVING MAX(population) FILTER (WHERE resident_kind = 'total')
    IS DISTINCT FROM SUM(COALESCE(population, 0)) FILTER (WHERE resident_kind <> 'total')

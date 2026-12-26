-- cancer_registry.incidence_by_age_and_prefecture_annual が、原典の構造どおりに読めていることを検証する。結果が0行ならテスト成功。
--
-- 1. 2016年から最新の年まで抜けが無く、毎年26部位、部位・性別ごとに50地域 × 22階級（不詳を含む）がそろう
-- 2. 47都道府県・外国・不詳の和は全国を下回らない。原典で全国より少し多いので、全部位の年の合計で 0.2% まで許す
-- 3. 男女の和は総数を超えない（総数は性別不詳を含む）
-- 4. 結腸と直腸の和は大腸に一致する

WITH t AS (
    SELECT * FROM {{ ref('cancer_registry_incidence_by_age_and_prefecture_annual') }}
),

by_area AS (
    SELECT year, site, sex, age_from,
        sum(new_cases) FILTER (WHERE area_code = '00000') AS japan,
        sum(new_cases) FILTER (WHERE area_code IS DISTINCT FROM '00000') AS parts
    FROM t GROUP BY ALL
),

by_sex AS (
    SELECT year, site, area_name, age_from,
        sum(new_cases) FILTER (WHERE sex = 'total') AS total,
        sum(new_cases) FILTER (WHERE sex <> 'total') AS parts
    FROM t GROUP BY ALL
),

colorectum AS (
    SELECT year, sex, area_name, age_from,
        sum(new_cases) FILTER (WHERE site = '大腸') AS total,
        sum(new_cases) FILTER (WHERE site IN ('結腸', '直腸')) AS parts
    FROM t GROUP BY ALL
)

SELECT 'years' AS check_name, count(DISTINCT year)::VARCHAR AS actual, (max(year) - 2015)::VARCHAR AS expected
FROM t HAVING count(DISTINCT year) <> max(year) - 2015 OR min(year) <> 2016

UNION ALL
SELECT 'sites ' || year, count(DISTINCT site)::VARCHAR, '26' FROM t GROUP BY year HAVING count(DISTINCT site) <> 26

UNION ALL
SELECT 'rows ' || year || ' ' || site || ' ' || sex, count(*)::VARCHAR, '1100'
FROM t GROUP BY year, site, sex
HAVING count(*) <> 1100 OR count(DISTINCT area_name) <> 50 OR count(DISTINCT coalesce(age_from, -1)) <> 22

UNION ALL
SELECT 'areas ' || year || ' ' || site || ' ' || sex || ' ' || coalesce(age_from, -1), parts::VARCHAR, japan::VARCHAR
FROM by_area WHERE NOT coalesce(parts >= japan, false)

UNION ALL
SELECT 'area total ' || year || ' ' || sex, sum(parts)::VARCHAR, sum(japan)::VARCHAR
FROM by_area WHERE site = '全部位' GROUP BY year, sex HAVING sum(parts) > sum(japan) * 1.002

UNION ALL
SELECT 'sexes ' || year || ' ' || site || ' ' || area_name || ' ' || coalesce(age_from, -1), parts::VARCHAR, total::VARCHAR
FROM by_sex WHERE NOT coalesce(parts <= total, false)

UNION ALL
SELECT 'colorectum ' || year || ' ' || sex || ' ' || area_name || ' ' || coalesce(age_from, -1), parts::VARCHAR, total::VARCHAR
FROM colorectum WHERE parts IS DISTINCT FROM total

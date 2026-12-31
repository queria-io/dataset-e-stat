{# 全国家計構造調査 都道府県別・品目別の消費支出 (household_structure.expenditure_by_item_and_prefecture) の検査。
   結果が0行ならテスト成功。

   - 全国と47都道府県 × 世帯の種類3 × 収支項目325 の 46,800 行がそろわない、または重複する
   - 上位の収支項目が表に無い
   - 内訳の和が上位の項目とずれる。各値は円単位に丸めてあるので、内訳の数 n に対して最大 (n + 1) / 2 ずれうる
   - 付帯値 (世帯数分布・集計世帯数・世帯人員など) が無い。単身世帯の18歳未満人員だけは原典に値が無い
   - 都道府県の世帯数分布の和が全国とずれる。丸めで最大24ずれうる
   - 二人以上と単身の消費支出を世帯数分布で加重平均した値が総世帯とずれる。丸めで最大1円ほどずれうる
   - 都道府県の支出を世帯数分布で加重平均した値が全国とずれる。値の無い県は 0 円として入れる。丸めで最大1円ほどずれうる
   - 段 (item_level) がコードと合わない。消費支出は3、10大費目 (6桁) は4、内訳は上位の項目より大きい
   - 付帯値の列の取り違え。単身世帯の世帯人員は1人、集計世帯数は世帯数分布より小さい、
     人数の内訳は世帯人員以下、世帯主の年齢は15歳以上100歳未満 #}
WITH t AS (
    SELECT * FROM {{ ref('household_structure_expenditure_by_item_and_prefecture') }}
),

total AS (
    SELECT * FROM t WHERE item_code = '2101'
),

row_count AS (
    SELECT 'row_count' AS check_name, NULL AS key, COUNT(*)::DOUBLE AS value
    FROM t
    HAVING COUNT(*) <> 46800
        OR COUNT(DISTINCT (area_code, household_type_code, item_code)) <> 46800
        OR COUNT(DISTINCT area_code) <> 48
        OR COUNT(DISTINCT household_type_code) <> 3
),

orphan AS (
    SELECT 'orphan' AS check_name, c.item_code AS key, NULL::DOUBLE AS value
    FROM t AS c
    LEFT JOIN t AS p
        ON c.area_code = p.area_code
        AND c.household_type_code = p.household_type_code
        AND c.item_parent = p.item_code
    WHERE c.item_code <> '2101' AND p.item_code IS NULL
),

item_level AS (
    SELECT 'item_level' AS check_name, c.item_code AS key, c.item_level::DOUBLE AS value
    FROM t AS c
    LEFT JOIN t AS p
        ON c.area_code = p.area_code
        AND c.household_type_code = p.household_type_code
        AND c.item_parent = p.item_code
    WHERE c.item_level IS NULL
        OR (c.item_code = '2101') <> (c.item_level = 3)
        OR (LENGTH(c.item_code) = 6) <> (c.item_level = 4)
        OR c.item_level <= p.item_level
),

attribute_range AS (
    SELECT
        'attribute_range' AS check_name,
        area_code || '/' || household_type_code AS key,
        NULL::DOUBLE AS value
    FROM total
    WHERE sample_households >= households
        OR (household_type_code = '2') <> (household_members = 1)
        OR household_members > 10
        OR members_under_18 > household_members
        OR members_65_and_over > household_members
        OR earners > household_members
        OR head_age NOT BETWEEN 15 AND 99
),

children AS (
    SELECT area_code, household_type_code, item_parent, SUM(expenditure_yen) AS total, COUNT(*) AS n
    FROM t
    GROUP BY area_code, household_type_code, item_parent
),

item_sum AS (
    SELECT
        'item_sum' AS check_name,
        p.area_code || '/' || p.household_type_code || '/' || p.item_code AS key,
        COALESCE(c.total, 0) - COALESCE(p.expenditure_yen, 0) AS value
    FROM t AS p
    INNER JOIN children AS c
        ON p.area_code = c.area_code
        AND p.household_type_code = c.household_type_code
        AND p.item_code = c.item_parent
    WHERE ABS(COALESCE(c.total, 0) - COALESCE(p.expenditure_yen, 0)) > (c.n + 1) / 2.0
),

missing_value AS (
    SELECT
        'missing_value' AS check_name,
        area_code || '/' || household_type_code || '/' || item_code AS key,
        NULL::DOUBLE AS value
    FROM t
    WHERE sample_households IS NULL
        OR households IS NULL
        OR household_members IS NULL
        OR members_65_and_over IS NULL
        OR earners IS NULL
        OR head_age IS NULL
        OR (members_under_18 IS NULL) <> (household_type_code = '2')
        OR (item_code = '2101' AND expenditure_yen IS NULL)
),

prefecture_households AS (
    SELECT
        'prefecture_households' AS check_name,
        household_type_code AS key,
        SUM(CASE WHEN area_level = 'national' THEN -households ELSE households END) AS value
    FROM total
    GROUP BY household_type_code
    HAVING COALESCE(ABS(value), 1e9) > 24
),

household_type_mean AS (
    SELECT
        'household_type_mean' AS check_name,
        area_code AS key,
        SUM(households * expenditure_yen) FILTER (WHERE household_type_code <> '0')
            / SUM(households) FILTER (WHERE household_type_code <> '0')
            - MAX(expenditure_yen) FILTER (WHERE household_type_code = '0') AS value
    FROM total
    GROUP BY area_code
    HAVING COALESCE(ABS(value), 1e9) > 1.5
),

prefecture_mean AS (
    SELECT
        'prefecture_mean' AS check_name,
        household_type_code || '/' || item_code AS key,
        SUM(households * COALESCE(expenditure_yen, 0)) FILTER (WHERE area_level = 'prefecture')
            / SUM(households) FILTER (WHERE area_level = 'prefecture')
            - COALESCE(MAX(expenditure_yen) FILTER (WHERE area_level = 'national'), 0) AS value
    FROM t
    GROUP BY household_type_code, item_code
    HAVING COALESCE(ABS(value), 1e9) > 1.5
)

SELECT * FROM row_count
UNION ALL SELECT * FROM orphan
UNION ALL SELECT * FROM item_level
UNION ALL SELECT * FROM item_sum
UNION ALL SELECT * FROM attribute_range
UNION ALL SELECT * FROM missing_value
UNION ALL SELECT * FROM prefecture_households
UNION ALL SELECT * FROM household_type_mean
UNION ALL SELECT * FROM prefecture_mean

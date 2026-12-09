{# 全国家計構造調査 年間収入階級別の消費支出 (household_structure.expenditure_by_income_class) の検査。
   結果が0行ならテスト成功。

   - 行が1つも無い (取得の絞りのコードが変わって何も取れなかった)
   - (年, 地域, 年間収入階級, 収支項目) の重複
   - 年間収入階級が 00 平均・01〜40・R1〜R3 の44区分そろわない収支項目
   - 収支項目が消費支出と10大費目の11項目そろわない年間収入階級
   - 10大費目の和が消費支出とずれる。各項目が円未満で丸められているので、11個の値の丸めで
     最大5.5円ずれうる。5円まで許す。2019年の表の実測の最大ずれは2円
   - 01〜40 の消費支出を世帯数分布で加重平均した値が平均 (00) とずれる。世帯数分布が
     推計に使う重みでなくなったら落ちる。1円まで許す。2019年の表の実測のずれは0.35円
   - 世帯数分布が推計世帯数でない。世帯数分布は1世帯単位の推計世帯数 (2019年の 00 は 51,229,953) で、
     01〜40 の和が 00 と一致する。40個の値の丸めで最大20ずれうるので20まで許す (実測のずれは1世帯)。
     1万分比に変わっても和は 00 (10000) と一致するので、00 が100万世帯に満たないときも落とす
   - 付帯値 (集計世帯数・世帯数分布・世帯人員・18歳未満人員・65歳以上人員・有業人員・
     世帯主の年齢) のどれかが NULL の年間収入階級。表章項目のコードが変わって取れなくなったら落ちる #}
{% set items = [
    '2101', '210101', '210102', '210103', '210104', '210105',
    '210106', '210107', '210108', '210109', '210110'
] %}
WITH t AS (
    SELECT * FROM {{ ref('household_structure_expenditure_by_income_class') }}
),

empty AS (
    SELECT 'empty' AS check_name, NULL AS key, NULL::DOUBLE AS difference
    FROM (SELECT COUNT(*) AS n FROM t)
    WHERE n = 0
),

duplicated AS (
    SELECT
        'duplicated' AS check_name,
        year || '/' || area_code || '/' || income_class_code || '/' || item_code AS key,
        COUNT(*)::DOUBLE AS difference
    FROM t
    GROUP BY year, area_code, income_class_code, item_code
    HAVING COUNT(*) > 1
),

class_codes AS (
    SELECT LPAD(n::VARCHAR, 2, '0') AS income_class_code FROM range(0, 41) AS r(n)
    UNION ALL
    SELECT * FROM (VALUES ('R1'), ('R2'), ('R3')) AS v(income_class_code)
),

item_codes AS (
    SELECT * FROM (VALUES {% for i in items %}('{{ i }}'){{ ", " if not loop.last }}{% endfor %}) AS v(item_code)
),

expected AS (
    SELECT g.year, g.area_code, c.income_class_code, i.item_code
    FROM (SELECT DISTINCT year, area_code FROM t) AS g
    CROSS JOIN class_codes AS c
    CROSS JOIN item_codes AS i
),

missing AS (
    SELECT
        'missing' AS check_name,
        e.year || '/' || e.area_code || '/' || e.income_class_code || '/' || e.item_code AS key,
        NULL::DOUBLE AS difference
    FROM expected AS e
    LEFT JOIN t
        ON e.year = t.year AND e.area_code = t.area_code
        AND e.income_class_code = t.income_class_code AND e.item_code = t.item_code
    WHERE t.expenditure IS NULL
),

unexpected AS (
    SELECT
        'unexpected' AS check_name,
        t.year || '/' || t.area_code || '/' || t.income_class_code || '/' || t.item_code AS key,
        NULL::DOUBLE AS difference
    FROM t
    LEFT JOIN expected AS e
        ON e.year = t.year AND e.area_code = t.area_code
        AND e.income_class_code = t.income_class_code AND e.item_code = t.item_code
    WHERE e.item_code IS NULL
),

major_groups AS (
    SELECT
        'major_groups_sum' AS check_name,
        year || '/' || area_code || '/' || income_class_code AS key,
        MAX(expenditure) FILTER (WHERE item_code = '2101')
            - SUM(expenditure) FILTER (WHERE item_code <> '2101') AS difference
    FROM t
    GROUP BY year, area_code, income_class_code
    HAVING ABS(difference) > 5
),

weighted AS (
    SELECT
        'weighted_mean' AS check_name,
        year || '/' || area_code AS key,
        MAX(expenditure) FILTER (WHERE income_class_code = '00')
            - SUM(expenditure * households) FILTER (WHERE NOT is_reclassified AND income_class_code <> '00')
            / SUM(households) FILTER (WHERE NOT is_reclassified AND income_class_code <> '00') AS difference
    FROM t
    WHERE item_code = '2101'
    GROUP BY year, area_code
    HAVING difference IS NULL OR ABS(difference) > 1
),

households_total AS (
    SELECT
        'households_total' AS check_name,
        year || '/' || area_code AS key,
        MAX(households) FILTER (WHERE income_class_code = '00')
            - SUM(households) FILTER (WHERE NOT is_reclassified AND income_class_code <> '00') AS difference
    FROM t
    WHERE item_code = '2101'
    GROUP BY year, area_code
    HAVING difference IS NULL
        OR ABS(difference) > 20
        OR MAX(households) FILTER (WHERE income_class_code = '00') < 1000000
),

attributes_missing AS (
    SELECT
        'attributes_missing' AS check_name,
        year || '/' || area_code || '/' || income_class_code AS key,
        NULL::DOUBLE AS difference
    FROM t
    WHERE item_code = '2101'
        AND (sample_households IS NULL OR households IS NULL OR household_members IS NULL
            OR members_under_18 IS NULL OR members_65_and_over IS NULL OR earners IS NULL
            OR head_age IS NULL)
)

SELECT * FROM empty
UNION ALL SELECT * FROM duplicated
UNION ALL SELECT * FROM missing
UNION ALL SELECT * FROM unexpected
UNION ALL SELECT * FROM major_groups
UNION ALL SELECT * FROM weighted
UNION ALL SELECT * FROM households_total
UNION ALL SELECT * FROM attributes_missing

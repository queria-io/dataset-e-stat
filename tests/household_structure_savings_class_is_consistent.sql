{# 全国家計構造調査 貯蓄現在高階級別の世帯 (household_structure.households_by_savings_class_and_prefecture) の検査。
   結果が0行ならテスト成功。

   - 全国と47都道府県 × 世帯の種類3 × 階級20 の 2,880 行がそろわない、または重複する
   - 01〜19 の世帯数分布の和が平均 (00) とずれる。各値の丸めで最大10ずれうる。2024年の表の実測の最大ずれは4
   - 二人以上と単身の世帯数分布の和が総世帯とずれる。丸めで最大1.5ずれうる。実測は1
   - 全国の1世帯当たり貯蓄現在高を世帯数分布で加重平均した値が平均 (00) とずれる。千円の丸めで
     最大1,000円ずれうる (実測は579円)。都道府県は標本の少ない階級の額が非公表なので比べない
   - 階級の1世帯当たり貯蓄現在高が、階級の下限・上限の外にある (階級の幅の読み違い) #}
WITH t AS (
    SELECT * FROM {{ ref('household_structure_households_by_savings_class_and_prefecture') }}
),

row_count AS (
    SELECT 'row_count' AS check_name, NULL AS key, COUNT(*)::DOUBLE AS value
    FROM t
    HAVING COUNT(*) <> 2880
        OR COUNT(DISTINCT area_code || household_type_code || savings_class_code) <> 2880
),

class_sum AS (
    SELECT
        'class_sum' AS check_name,
        area_code || '/' || household_type_code AS key,
        SUM(households) FILTER (WHERE savings_class_code <> '00')
            - MAX(households) FILTER (WHERE savings_class_code = '00') AS value
    FROM t
    GROUP BY area_code, household_type_code
    HAVING COALESCE(ABS(value), 1e9) > 10
),

household_type_sum AS (
    SELECT
        'household_type_sum' AS check_name,
        area_code || '/' || savings_class_code AS key,
        COALESCE(SUM(households) FILTER (WHERE household_type_code = '0'), 0)
            - COALESCE(SUM(households) FILTER (WHERE household_type_code <> '0'), 0) AS value
    FROM t
    GROUP BY area_code, savings_class_code
    HAVING ABS(value) > 1.5
),

national_mean AS (
    SELECT
        'national_mean' AS check_name,
        household_type_code AS key,
        SUM(households * savings_per_household_yen) FILTER (WHERE savings_class_code <> '00')
            / SUM(households) FILTER (WHERE savings_class_code <> '00')
            - MAX(savings_per_household_yen) FILTER (WHERE savings_class_code = '00') AS value
    FROM t
    WHERE area_level = 'national'
    GROUP BY household_type_code
    HAVING COALESCE(ABS(value), 1e9) > 1000
),

out_of_class AS (
    SELECT
        'out_of_class' AS check_name,
        area_code || '/' || household_type_code || '/' || savings_class_code AS key,
        savings_per_household_yen AS value
    FROM t
    WHERE savings_class_code <> '00'
        AND (
            savings_lower IS NULL
            OR savings_per_household_yen < savings_lower * 10000
            OR savings_per_household_yen > savings_upper * 10000
        )
)

SELECT * FROM row_count
UNION ALL SELECT * FROM class_sum
UNION ALL SELECT * FROM household_type_sum
UNION ALL SELECT * FROM national_mean
UNION ALL SELECT * FROM out_of_class

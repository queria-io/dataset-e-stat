{# 全国家計構造調査 住居の所有関係別の資産・負債 (household_structure.assets_by_type_and_tenure) の検査。
   結果が0行ならテスト成功。

   - 世帯の種類3 × 所有関係8 × 資産・負債の種類27 の 648 行がそろわない、または重複する
   - 所有関係の内訳 (持ち家・民営借家・公営借家・都市再生機構等借家・給与住宅・寮) を世帯数分布で加重平均した額が、
     平均 (0) とずれる。千円の丸めで最大1,000円ずれうる (実測は837円)
   - 純金融資産が貯蓄と負債の差とずれる。丸めで最大1,500円ずれうる #}
WITH t AS (
    SELECT * FROM {{ ref('household_structure_assets_by_type_and_tenure') }}
),

row_count AS (
    SELECT 'row_count' AS check_name, NULL AS key, COUNT(*)::DOUBLE AS value
    FROM t
    HAVING COUNT(*) <> 648
        OR COUNT(DISTINCT household_type_code || '/' || tenure_code || '/' || asset_type_code) <> 648
),

tenure_mean AS (
    SELECT
        'tenure_mean' AS check_name,
        household_type_code || '/' || asset_type_code AS key,
        SUM(households * COALESCE(amount_per_household_yen, 0)) FILTER (WHERE tenure_code IN ('1', '21', '22', '23', '24', '3'))
            / SUM(households) FILTER (WHERE tenure_code IN ('1', '21', '22', '23', '24', '3'))
            - MAX(amount_per_household_yen) FILTER (WHERE tenure_code = '0') AS value
    FROM t
    GROUP BY household_type_code, asset_type_code
    HAVING COALESCE(ABS(value), 1e9) > 1000
),

net_assets AS (
    SELECT
        'net_assets' AS check_name,
        household_type_code || '/' || tenure_code AS key,
        MAX(amount_per_household_yen) FILTER (WHERE asset_type_code = '2')
            - MAX(amount_per_household_yen) FILTER (WHERE asset_type_code = '21')
            + COALESCE(MAX(amount_per_household_yen) FILTER (WHERE asset_type_code = '22'), 0) AS value
    FROM t
    GROUP BY household_type_code, tenure_code
    HAVING ABS(value) > 1500
)

SELECT * FROM row_count
UNION ALL SELECT * FROM tenure_mean
UNION ALL SELECT * FROM net_assets

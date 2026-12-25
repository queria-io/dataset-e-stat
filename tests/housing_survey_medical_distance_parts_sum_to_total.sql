{# 最寄りの医療機関までの距離の内訳 (1〜4) の合計が総数 (0) を超えず、総数の 8 割以上であること
   (総数に距離の分からない世帯が含まれていても通るように幅を取る)。距離の区分コードが 0〜4 以外に
   なったり、世帯の型の軸と入れ替わったりしたら落ちる。世帯の型は総数 (0) の行だけで比べる。
   値は丸めてあるので、合計は 250 世帯まで総数を超えてよい。 #}
WITH t AS (
    SELECT
        area_code,
        COUNT(*) FILTER (WHERE distance_code = '0') AS total_rows,
        MAX(households) FILTER (WHERE distance_code = '0') AS total,
        SUM(COALESCE(households, 0)) FILTER (WHERE distance_code IN ('1', '2', '3', '4')) AS parts,
        COUNT(*) FILTER (WHERE distance_code NOT IN ('0', '1', '2', '3', '4')) AS other_codes
    FROM {{ ref('housing_survey_households_by_household_type_and_medical_distance') }}
    WHERE household_type_code = '0'
    GROUP BY area_code
)

SELECT *
FROM t
WHERE total_rows <> 1
    OR other_codes > 0
    OR parts IS NULL
    OR parts > COALESCE(total, 0) + 250
    OR parts < 0.8 * COALESCE(total, 0) - 250

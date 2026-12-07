-- patient_survey.rate_by_disease が、原典の構造どおりに読めていることを検証する。
-- 結果が0行ならテスト成功。
--
-- 原典（令和5年患者調査 都道府県編 第37表）は 傷病分類60 × 都道府県48（全国を含む）×
-- 入院－外来・施設の種類7 = 20,160セル。stg は1セル1行に直しているだけなので、
-- セル数と軸の数が合うかで、コード変換（cat02 - 1 の都道府県コード、傷病分類の分解）の崩れを見る。
--
-- 受療率は人口10万対の整数に丸めた値なので、足し上げは丸め誤差の分だけずれる。
-- 傷病大分類（再掲を除く21区分）が全部載っているセルは、総数との差が 21 × 0.5 + 0.5 = 11 以内、
-- 入院・外来の総数は施設の種類の和との差が 3 × 0.5 + 0.5 = 2 以内に収まる。
-- 再掲は大分類の内訳の一部なので、大分類の和には含めない（含めると二重に数える）。
-- 秘匿ではなく「該当なし」「調査していない区分」が NULL になるので、NULL を含む組は和を取らない。

WITH mart AS (
    SELECT * FROM {{ ref('rate_by_disease') }}
),

chapter_sums AS (
    SELECT prefecture_code, care_code,
        SUM(rate_per_100k) AS chapter_sum,
        COUNT(rate_per_100k) AS chapter_cells
    FROM mart
    WHERE disease_kind = 'chapter'
    GROUP BY prefecture_code, care_code
),

totals AS (
    SELECT prefecture_code, care_code, rate_per_100k AS total
    FROM mart
    WHERE disease_kind = 'total'
),

facility_sums AS (
    SELECT prefecture_code, disease_code, care_type,
        MAX(rate_per_100k) FILTER (WHERE facility_type = '総数') AS total,
        SUM(rate_per_100k) FILTER (WHERE facility_type <> '総数') AS parts_sum,
        COUNT(*) FILTER (WHERE facility_type <> '総数' AND rate_per_100k IS NULL) AS null_parts
    FROM mart
    GROUP BY prefecture_code, disease_code, care_type
)

SELECT 'セル数が 60 × 48 × 7 = 20160 でない' AS violation, CAST(COUNT(*) AS VARCHAR) AS detail
FROM mart
HAVING COUNT(*) <> 20160

UNION ALL

SELECT '傷病分類・都道府県・施設の種類の組が一意でない',
    disease_code || ' ' || prefecture_code || ' ' || care_code
FROM mart
GROUP BY disease_code, prefecture_code, care_code
HAVING COUNT(*) > 1

UNION ALL

SELECT '都道府県コードが 00（全国）と 01〜47 の48種でない', CAST(COUNT(DISTINCT prefecture_code) AS VARCHAR)
FROM mart
HAVING COUNT(DISTINCT prefecture_code) <> 48
    OR COUNT(*) FILTER (WHERE prefecture_code = '00' AND prefecture_name <> '全国') > 0
    OR COUNT(*) FILTER (WHERE prefecture_code = '13' AND prefecture_name <> '東京') > 0
    OR COUNT(*) FILTER (WHERE prefecture_code = '47' AND prefecture_name <> '沖縄') > 0

UNION ALL

SELECT '傷病分類の種別が total 1・chapter 21（番号が1〜19・21・22）でない',
    CAST(COUNT(*) FILTER (WHERE disease_kind = 'total') AS VARCHAR) || ' '
    || CAST(COUNT(*) FILTER (WHERE disease_kind = 'chapter') AS VARCHAR)
FROM (SELECT DISTINCT disease_code, disease_kind, chapter_no FROM mart)
HAVING COUNT(*) FILTER (WHERE disease_kind = 'total') <> 1
    OR COUNT(*) FILTER (WHERE disease_kind = 'chapter') <> 21
    OR COUNT(*) FILTER (WHERE disease_kind IN ('chapter', 'reentry') AND chapter_no IS NULL) > 0

UNION ALL

SELECT '入院－外来・施設の種類が7区分に分解できていない', care_code || ' ' || COALESCE(care_type, 'NULL') || ' ' || COALESCE(facility_type, 'NULL')
FROM (SELECT DISTINCT care_code, care_type, facility_type FROM mart)
WHERE care_type IS NULL OR facility_type IS NULL
    OR care_type NOT IN ('入院', '外来')
    OR facility_type NOT IN ('総数', '病院', '一般診療所', '歯科診療所')

UNION ALL

SELECT '全国の総数の受療率が NULL か 0 以下', care_code
FROM mart
WHERE prefecture_code = '00' AND disease_kind = 'total' AND (rate_per_100k IS NULL OR rate_per_100k <= 0)

UNION ALL

SELECT '負の受療率がある', disease_code || ' ' || prefecture_code || ' ' || care_code
FROM mart
WHERE rate_per_100k < 0

UNION ALL

SELECT '傷病大分類の和が総数と丸め誤差を超えてずれる',
    c.prefecture_code || ' ' || c.care_code || ' ' || CAST(c.chapter_sum AS VARCHAR) || ' ' || CAST(t.total AS VARCHAR)
FROM chapter_sums c
JOIN totals t USING (prefecture_code, care_code)
WHERE c.chapter_cells = 21 AND t.total IS NOT NULL AND ABS(c.chapter_sum - t.total) > 11

UNION ALL

SELECT '施設の種類の和が入院・外来の総数と丸め誤差を超えてずれる',
    prefecture_code || ' ' || disease_code || ' ' || care_type
FROM facility_sums
WHERE null_parts = 0 AND total IS NOT NULL AND ABS(parts_sum - total) > 2

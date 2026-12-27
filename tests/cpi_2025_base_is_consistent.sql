-- 2025年基準の消費者物価指数の mart が、原典の構造どおりに読めていることを検証する。
-- 結果が0行ならテスト成功。
--
-- 2025年平均の指数はどの品目・地域でも 100 になる。別の基準の表を取り込んだときと、
-- 表章・品目・時間の列を取り違えたときは、ここが崩れる。

WITH prices AS (
    SELECT * FROM {{ ref('cpi_price_indexes_by_item_2025_base') }}
)

SELECT '2025年平均の指数が100でない' AS problem, item_name AS detail, area_name AS area, value
FROM prices
WHERE tab = '1' AND time_name = '2025年' AND value IS DISTINCT FROM 100

UNION ALL

SELECT '表章項目の名前か単位が違う', ANY_VALUE(tab_name), ANY_VALUE(unit), COUNT(*)
FROM prices
WHERE (tab, tab_name, COALESCE(unit, '')) NOT IN (
    ('1', '指数', ''),
    ('2', '前月比・前年比・前年度比', '%'),
    ('3', '前年同月比', '%')
)
HAVING COUNT(*) > 0

UNION ALL

SELECT '指数か変化率の行が全国の総合に無い', t.tab, NULL, NULL
FROM (VALUES ('1'), ('2'), ('3')) AS t (tab)
WHERE NOT EXISTS (
    SELECT 1 FROM prices
    WHERE prices.tab = t.tab AND item_code = '0001' AND area_code = '00000' AND value IS NOT NULL
)

UNION ALL

SELECT '月次・年次・年度のどれでもない時間軸', time_name, NULL, NULL
FROM (SELECT DISTINCT time_name, year FROM prices)
WHERE year IS NULL OR NOT regexp_full_match(time_name, '\d{4}年(度|\d{1,2}月)?')

UNION ALL

SELECT '市の地域コードが地域名の先頭のコードと違う', area_code, area_name, NULL
FROM (SELECT DISTINCT area_code, area_name FROM prices)
WHERE area_code >= '01000' AND NOT starts_with(area_name, area_code || ' ')

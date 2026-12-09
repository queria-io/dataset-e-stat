{{ config(materialized='ephemeral') }}

-- 原典の行見出し (「全国計」と都道府県名) を標準地域コードに当てる。
-- 都道府県名は原典も current_area も正式名 (北海道・東京都・大阪府 など) なので、名前で当てる。
WITH labels AS (
    SELECT DISTINCT prefecture_name FROM {{ ref('stg_energy_consumption_industry') }}
    UNION
    SELECT DISTINCT prefecture_name FROM {{ ref('stg_energy_consumption_energy_type') }}
),

prefecture AS (
    SELECT prefecture_code, prefecture
    FROM {{ ref('current_area') }}
    WHERE area_kind = 'prefecture'
)

SELECT
    l.prefecture_name AS label,
    CASE WHEN l.prefecture_name = '全国計' THEN '00000' ELSE p.prefecture_code || '000' END AS area,
    CASE WHEN l.prefecture_name = '全国計' THEN '全国' ELSE p.prefecture END AS area_name,
    p.prefecture_code AS prefecture_code
FROM labels l
LEFT JOIN prefecture p ON p.prefecture = l.prefecture_name

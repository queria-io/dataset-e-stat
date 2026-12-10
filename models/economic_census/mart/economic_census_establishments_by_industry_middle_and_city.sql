{# 地域 × 産業の1行に事業所数と従業者数を開く。
   「-」(該当数字なし) は 0 にする (stg のコメント)。 #}
SELECT
    area AS area_code,
    ANY_VALUE(area_name) AS area_name,
    ANY_VALUE(area_level) AS area_level,
    ANY_VALUE(parent_area) AS parent_area,
    cat01 AS industry_code,
    ANY_VALUE(industry_name) AS industry_name,
    ANY_VALUE(industry_level) AS industry_level,
    ANY_VALUE(parent_industry) AS parent_industry,
    CAST(COALESCE(MAX(value) FILTER (WHERE tab = '102-2021'), 0) AS BIGINT) AS establishments,
    CAST(COALESCE(MAX(value) FILTER (WHERE tab = '113-2021'), 0) AS BIGINT) AS employees
FROM {{ ref('stg_economic_census_industry_middle') }}
GROUP BY area, cat01

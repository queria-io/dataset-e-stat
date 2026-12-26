{# 「コード_名前」のセルをコードと名前に分け、値を数にする。
   - は該当数字なしなので 0、X (秘匿) と ... (集計していない) は NULL にする。
   地域識別コードは a=全国・都道府県、1=政令指定都市・特別区部、2=市、3=町村、0=区。
   区の親は、同じ都道府県でコードが区より小さい政令指定都市・特別区部のうち最も近いもの。 #}
WITH cells AS (
    SELECT
        area_kind,
        split_part(area, '_', 1) AS area_code,
        substr(area, strpos(area, '_') + 1) AS area_name,
        split_part(industry, '_', 1) AS industry_code,
        substr(industry, strpos(industry, '_') + 1) AS industry_name,
        split_part(organization, '_', 1) AS organization_code,
        substr(organization, strpos(organization, '_') + 1) AS organization,
        {% for column in ['establishments', 'employees', 'sales_million_yen'] -%}
        CASE {{ column }} WHEN '-' THEN 0 ELSE TRY_CAST({{ column }} AS BIGINT) END AS {{ column }},
        {% endfor -%}
        source_url
    FROM {{ ref('raw_economic_census_2024_industry') }}
),

cities AS (
    SELECT DISTINCT area_code FROM cells WHERE area_kind = '1'
),

wards AS (
    SELECT w.area_code, c.area_code AS parent_area
    FROM (SELECT DISTINCT area_code FROM cells WHERE area_kind = '0') w
    ASOF JOIN cities c ON substr(w.area_code, 1, 2) = substr(c.area_code, 1, 2) AND w.area_code >= c.area_code
)

SELECT
    cells.area_code,
    cells.area_name,
    CASE
        WHEN cells.area_code = '00000' THEN 'national'
        WHEN cells.area_kind = 'a' THEN 'prefecture'
        WHEN cells.area_kind = '0' THEN 'ward'
        WHEN cells.area_kind IN ('1', '2', '3') THEN 'municipality'
    END AS area_level,
    CASE
        WHEN cells.area_code = '00000' THEN NULL
        WHEN cells.area_kind = 'a' THEN '00000'
        WHEN cells.area_kind = '0' THEN wards.parent_area
        ELSE substr(cells.area_code, 1, 2) || '000'
    END AS parent_area,
    cells.industry_code,
    cells.industry_name,
    CASE WHEN cells.industry_code IN ('AR', 'AB', 'CR') THEN 1 ELSE length(cells.industry_code) + 1 END AS industry_level,
    CASE
        WHEN cells.industry_code IN ('AR', 'AB', 'CR') THEN NULL
        WHEN length(cells.industry_code) = 1 THEN 'CR'
        ELSE substr(cells.industry_code, 1, 1)
    END AS parent_industry,
    cells.organization_code,
    cells.organization,
    cells.organization_code IN ('S1', 'S2') AS is_reprint,
    cells.establishments,
    cells.employees,
    cells.sales_million_yen,
    cells.source_url
FROM cells
LEFT JOIN wards ON cells.area_code = wards.area_code AND cells.area_kind = '0'

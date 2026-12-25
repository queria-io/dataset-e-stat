{# 「コード_名前」のセルをコードと名前に分け、値を数にする。
   - は該当数字なしなので 0、X (秘匿) と ... (集計範囲外) は NULL にする。
   地域識別コードは a=全国・都道府県、1=政令指定都市・特別区部、2=市、3=町村、0=区。
   区の親は、同じ都道府県でコードが区より小さい政令指定都市・特別区部のうち最も近いもの。 #}
WITH cells AS (
    SELECT
        year,
        area_kind,
        split_part(area, '_', 1) AS area_code,
        substr(area, strpos(area, '_') + 1) AS area_name,
        industry_code,
        substr(industry, strpos(industry, '_') + 1) AS industry_name,
        industry_depth::INTEGER AS industry_level,
        split_part(organization, '_', 1) AS organization_code,
        substr(organization, strpos(organization, '_') + 1) AS organization,
        {% for column in ['establishments', 'employees', 'regular_employees'] -%}
        CASE {{ column }} WHEN '-' THEN 0 ELSE TRY_CAST({{ column }} AS BIGINT) END AS {{ column }},
        {% endfor -%}
        source_url
    FROM {{ ref('raw_business_register_establishment') }}
),

cities AS (
    SELECT DISTINCT year, area_code FROM cells WHERE area_kind = '1'
),

wards AS (
    SELECT w.year, w.area_code, c.area_code AS parent_area
    FROM (SELECT DISTINCT year, area_code FROM cells WHERE area_kind = '0') w
    ASOF JOIN cities c
        ON w.year = c.year AND substr(w.area_code, 1, 2) = substr(c.area_code, 1, 2) AND w.area_code >= c.area_code
)

SELECT
    cells.year,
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
    cells.industry_level,
    CASE
        WHEN cells.industry_code = 'AS' THEN NULL
        WHEN cells.industry_code IN ('AR', 'S') THEN 'AS'
        WHEN cells.industry_code IN ('AB', 'CR') THEN 'AR'
        WHEN cells.industry_level = 2 THEN 'CR'
        WHEN cells.industry_level = 3 THEN substr(cells.industry_code, 1, 1)
    END AS parent_industry,
    cells.organization_code,
    cells.organization,
    cells.establishments,
    cells.employees,
    cells.regular_employees,
    cells.source_url
FROM cells
LEFT JOIN wards ON cells.year = wards.year AND cells.area_code = wards.area_code AND cells.area_kind = '0'

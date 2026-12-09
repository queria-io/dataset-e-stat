SELECT
    r.fiscal_year,
    a.area AS area_code,
    a.area_name,
    a.prefecture_code,
    r.industry_code,
    r.industry_name,
    r.parent_industry_code,
    r.value AS energy_tj
FROM {{ ref('stg_energy_consumption_industry') }} r
JOIN {{ ref('energy_consumption_area') }} a ON a.label = r.prefecture_name

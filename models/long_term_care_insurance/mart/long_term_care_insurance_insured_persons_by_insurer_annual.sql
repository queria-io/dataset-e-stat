SELECT
    i.fiscal_year,
    s.prefecture_code,
    i.prefecture,
    i.insurer_name,
    s.insurer_kind,
    s.area_code,
    i.category,
    i.value
FROM {{ ref('stg_kaigo_insurance_insured') }} i
JOIN {{ ref('long_term_care_insurance_insurers') }} s
    ON s.fiscal_year = i.fiscal_year
    AND s.prefecture = i.prefecture
    AND s.insurer_name IS NOT DISTINCT FROM i.insurer_name

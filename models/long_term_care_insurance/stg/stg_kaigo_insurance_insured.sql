{# 保険者別 第1号被保険者数。raw の列をそのまま使う #}

SELECT fiscal_year, prefecture_name AS prefecture, insurer_name, category, value
FROM {{ ref('raw_kaigo_insurance_insured') }}

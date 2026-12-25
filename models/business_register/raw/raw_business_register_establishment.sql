{# 中間年経済構造統計（試算値）事業所に関する集計 第1-2表。Excel のセルを地域 × 産業 × 経営組織の行にしたもの。
   手元でだけ取り込む (load_local.py business_register)。source がまだ無いカタログでは 0 行にする。 #}
{% if local_source_loaded('business_register_establishment') %}
SELECT
    year,
    area_kind,
    area,
    industry_depth,
    industry_code,
    industry,
    organization,
    establishments,
    employees,
    regular_employees,
    source_url,
    page_url
FROM {{ source('estat_source', 'business_register_establishment') }}
{% else %}
SELECT
    NULL::INTEGER AS year, NULL::VARCHAR AS area_kind, NULL::VARCHAR AS area, NULL::VARCHAR AS industry_depth,
    NULL::VARCHAR AS industry_code, NULL::VARCHAR AS industry, NULL::VARCHAR AS organization,
    NULL::VARCHAR AS establishments, NULL::VARCHAR AS employees, NULL::VARCHAR AS regular_employees,
    NULL::VARCHAR AS source_url, NULL::VARCHAR AS page_url
WHERE FALSE
{% endif %}

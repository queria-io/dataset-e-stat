{# 令和6年経済センサス‐基礎調査 参考表 第3表。Excel のセルを地域 × 産業 × 経営組織の行にしたもの。
   手元でだけ取り込む (load_local.py economic_census_2024)。source がまだ無いカタログでは 0 行にする。 #}
{% if local_source_loaded('economic_census_2024_industry') %}
SELECT area_kind, area, industry, organization, establishments, employees, sales_million_yen, source_url
FROM {{ source('estat_source', 'economic_census_2024_industry') }}
{% else %}
SELECT
    NULL::VARCHAR AS area_kind, NULL::VARCHAR AS area, NULL::VARCHAR AS industry, NULL::VARCHAR AS organization,
    NULL::VARCHAR AS establishments, NULL::VARCHAR AS employees, NULL::VARCHAR AS sales_million_yen,
    NULL::VARCHAR AS source_url
WHERE FALSE
{% endif %}

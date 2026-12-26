{# 令和4年就業構造基本調査 地域編 第23表。Excel・CSV のセルをそのまま行にしたもの。
   手元でだけ取り込む (load_local.py)。source がまだ無いカタログでは 0 行にする。 #}
{% if local_source_loaded('employment_structure_income_age') %}
SELECT area, sex, marital_status, status, income, item, value, source_url
FROM {{ source('estat_source', 'employment_structure_income_age') }}
{% else %}
SELECT NULL::VARCHAR AS area, NULL::VARCHAR AS sex, NULL::VARCHAR AS marital_status, NULL::VARCHAR AS status, NULL::VARCHAR AS income, NULL::VARCHAR AS item, NULL::VARCHAR AS value, NULL::VARCHAR AS source_url
WHERE FALSE
{% endif %}

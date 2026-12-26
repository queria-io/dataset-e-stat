{# 令和3年経済センサス‐活動調査 事業所に関する集計 第31表。Excel・CSV のセルをそのまま行にしたもの。
   手元でだけ取り込む (load_local.py)。source がまだ無いカタログでは 0 行にする。 #}
{% if local_source_loaded('economic_census_small_area_industry') %}
SELECT area, city_code, city_name, town_name, organization, item, value, source_url
FROM {{ source('estat_source', 'economic_census_small_area_industry') }}
{% else %}
SELECT NULL::VARCHAR AS area, NULL::VARCHAR AS city_code, NULL::VARCHAR AS city_name, NULL::VARCHAR AS town_name, NULL::VARCHAR AS organization, NULL::VARCHAR AS item, NULL::VARCHAR AS value, NULL::VARCHAR AS source_url
WHERE FALSE
{% endif %}

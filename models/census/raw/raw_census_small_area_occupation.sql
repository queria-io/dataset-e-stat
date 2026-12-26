{# 令和2年国勢調査 小地域集計 職業（大分類）別就業者数。Excel・CSV のセルをそのまま行にしたもの。
   手元でだけ取り込む (load_local.py)。source がまだ無いカタログでは 0 行にする。 #}
{% if local_source_loaded('census_small_area_occupation') %}
SELECT area_code, city_name, area_name, secrecy_code, merged_into, item, value, source_url
FROM {{ source('estat_source', 'census_small_area_occupation') }}
{% else %}
SELECT NULL::VARCHAR AS area_code, NULL::VARCHAR AS city_name, NULL::VARCHAR AS area_name, NULL::VARCHAR AS secrecy_code, NULL::VARCHAR AS merged_into, NULL::VARCHAR AS item, NULL::VARCHAR AS value, NULL::VARCHAR AS source_url
WHERE FALSE
{% endif %}

{# 平成27年国勢調査の町丁・字等の境界の GML の図形。手元でだけ取り込む (load_local.py)。source がまだ無いカタログでは 0 行にする。 #}
{% if local_source_loaded('census_boundary_2015') %}
SELECT key_code, prefecture_code, prefecture, city_code, city_and_county, area_name, hcode, duplicate_symbol, enclave_symbol, island_symbol, population, households, geometry_wkb
FROM {{ source('estat_source', 'census_boundary_2015') }}
{% else %}
SELECT NULL::VARCHAR AS key_code, NULL::VARCHAR AS prefecture_code, NULL::VARCHAR AS prefecture, NULL::VARCHAR AS city_code, NULL::VARCHAR AS city_and_county, NULL::VARCHAR AS area_name, NULL::INTEGER AS hcode, NULL::VARCHAR AS duplicate_symbol, NULL::VARCHAR AS enclave_symbol, NULL::VARCHAR AS island_symbol, NULL::INTEGER AS population, NULL::INTEGER AS households, NULL::BLOB AS geometry_wkb
WHERE FALSE
{% endif %}

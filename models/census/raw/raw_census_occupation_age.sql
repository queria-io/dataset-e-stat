{# 令和2年国勢調査 就業状態等基本集計 第9-3表。Excel・CSV のセルをそのまま行にしたもの。
   手元でだけ取り込む (load_local.py)。source がまだ無いカタログでは 0 行にする。 #}
{% if local_source_loaded('census_occupation_age') %}
SELECT area_kind, area, sex, occupation, item, value, source_url
FROM {{ source('estat_source', 'census_occupation_age') }}
{% else %}
SELECT NULL::VARCHAR AS area_kind, NULL::VARCHAR AS area, NULL::VARCHAR AS sex, NULL::VARCHAR AS occupation, NULL::VARCHAR AS item, NULL::VARCHAR AS value, NULL::VARCHAR AS source_url
WHERE FALSE
{% endif %}

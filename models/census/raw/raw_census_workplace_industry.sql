{# 令和2年国勢調査 従業地・通学地による人口・就業状態等集計 第11-1表。Excel・CSV のセルをそのまま行にしたもの。
   手元でだけ取り込む (load_local.py)。source がまだ無いカタログでは 0 行にする。 #}
{% if local_source_loaded('census_workplace_industry') %}
SELECT area_kind, area, sex, age, item, value, source_url
FROM {{ source('estat_source', 'census_workplace_industry') }}
{% else %}
SELECT NULL::VARCHAR AS area_kind, NULL::VARCHAR AS area, NULL::VARCHAR AS sex, NULL::VARCHAR AS age, NULL::VARCHAR AS item, NULL::VARCHAR AS value, NULL::VARCHAR AS source_url
WHERE FALSE
{% endif %}

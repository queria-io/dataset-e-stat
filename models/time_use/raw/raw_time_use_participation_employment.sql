{# 令和3年社会生活基本調査 生活行動編の行動者率（就業状態別）。Excel のセルをそのまま行にしたもの。
   手元でだけ取り込む (load_local.py)。source がまだ無いカタログでは 0 行にする。 #}
{% if local_source_loaded('time_use_participation_employment') %}
SELECT sex, area, employment_status, age, population, label, item, value, source_url
FROM {{ source('estat_source', 'time_use_participation_employment') }}
{% else %}
SELECT NULL::VARCHAR AS sex, NULL::VARCHAR AS area, NULL::VARCHAR AS employment_status, NULL::VARCHAR AS age, NULL::VARCHAR AS population, NULL::VARCHAR AS label, NULL::VARCHAR AS item, NULL::VARCHAR AS value, NULL::VARCHAR AS source_url
WHERE FALSE
{% endif %}

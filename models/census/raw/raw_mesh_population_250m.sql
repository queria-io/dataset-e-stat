{# 令和2年国勢調査 250mメッシュ「人口及び世帯」。
   全国で約5,800万行ある。raw は ephemeral で、mart (census_population_by_mesh_250m) は変わった1次メッシュだけを書くので、毎日の CI で全行を書き直さない。
   ロードは手元でだけ行う (load_local_mesh.py)。source がまだ無いカタログでは 0 行にする。
   分類は cat01=年齢別人口・世帯の種類別世帯数等、cat02=秘匿・合算区分、area=メッシュコード(10桁)。 #}
{% if local_source_loaded('mesh_population_250m') %}
SELECT
    cat01, cat02, area, unit, value,
    cat01_metadata, cat02_metadata
FROM {{ source('estat_source', 'mesh_population_250m') }}
{% else %}
SELECT
    NULL::VARCHAR AS cat01, NULL::VARCHAR AS cat02, NULL::VARCHAR AS area, NULL::VARCHAR AS unit,
    NULL::DOUBLE AS value, NULL::JSON AS cat01_metadata, NULL::JSON AS cat02_metadata
WHERE FALSE
{% endif %}

{# 令和2年国勢調査 250mメッシュ別の人口・世帯 (縦持ち)。
   全国で約5,800万行を毎日の CI で書き直さないよう、変わった1次メッシュだけを書く。 #}
{{ config(
    materialized='incremental',
    incremental_strategy='replace_partitions',
    partitioned_by='mesh_80km_code'
) }}
SELECT * RENAME (cat01 AS item_code) FROM {{ ref('stg_mesh_population_250m') }}

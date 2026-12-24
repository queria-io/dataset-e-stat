{# 参考表のうち転出先別の表 (前住地ごとに転出先を並べる)。キーは年・前住地・現住地・性別・年齢。 #}
{# 約7,200万行あるので、変わった年だけを書く。毎日の CI で全行を書き直さないため。 #}
{{ config(
    materialized='incremental',
    incremental_strategy='replace_partitions',
    partitioned_by='year'
) }}
SELECT
    year,
    origin_code,
    origin_name,
    origin_level,
    origin_parent,
    destination_code,
    destination_name,
    destination_level,
    destination_parent,
    sex_code,
    sex,
    age_code,
    age,
    nationality_code,
    nationality,
    movers
FROM {{ ref('stg_migration_od') }}
WHERE table_kind = 'outflow'

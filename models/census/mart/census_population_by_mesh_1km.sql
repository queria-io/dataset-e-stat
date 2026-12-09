{# 令和2年国勢調査 1kmメッシュ別の人口・世帯 (縦持ち)。 #}
SELECT * FROM {{ ref('stg_mesh_population') }}

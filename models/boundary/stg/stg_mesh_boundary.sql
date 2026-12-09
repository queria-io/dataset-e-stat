SELECT
    KEY_CODE AS mesh_code,
    SUBSTR(KEY_CODE, 1, 4) AS mesh_80km_code,
    SUBSTR(KEY_CODE, 1, 6) AS mesh_10km_code,
    geom AS geometry
FROM {{ ref('raw_mesh_boundary') }}
WHERE geom IS NOT NULL

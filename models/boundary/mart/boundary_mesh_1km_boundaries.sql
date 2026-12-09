SELECT
    mesh_code,
    mesh_80km_code,
    mesh_10km_code,
    geometry
FROM {{ ref('stg_mesh_boundary') }}

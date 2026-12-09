SELECT
    area_code,
    area_level,
    prefecture_code,
    prefecture,
    port_name,
    flow_code,
    flow_name,
    time,
    year,
    cargo_tons,
    is_cargo_tons_derived,
    general_tons,
    ferry_tons,
    transshipment_tons
FROM {{ ref('stg_port_cargo_tonnage_annual') }}

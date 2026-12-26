SELECT
    year,
    household_type_code,
    household_type,
    tenure_code,
    tenure,
    asset_type_code,
    asset_type,
    sample_households,
    households,
    amount_per_household_yen
FROM {{ ref('stg_household_structure_assets_tenure') }}
ORDER BY household_type_code, tenure_code, asset_type_code

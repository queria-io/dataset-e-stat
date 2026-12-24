SELECT * EXCLUDE (_unit)
FROM {{ source('estat_source', 'census_2025_small_area_household_type') }}

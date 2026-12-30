SELECT
    cat01, cat02, cat03, area, value,
    cat01_metadata, cat02_metadata, cat03_metadata, area_metadata
FROM {{ source('estat_source', 'census_2025_previous_residence_age') }}

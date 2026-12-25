SELECT
    cat01, cat02, area, time, value,
    cat01_metadata, cat02_metadata, area_metadata
FROM {{ source('estat_source', 'time_use_population_2006') }}

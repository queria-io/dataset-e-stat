SELECT
    tab, cat01, cat02, cat03, area, time, value,
    cat01_metadata, cat02_metadata, cat03_metadata, area_metadata
FROM {{ source('estat_source', 'time_use_population_2021') }}

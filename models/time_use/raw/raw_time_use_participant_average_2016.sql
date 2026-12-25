SELECT
    cat01, cat02, cat03, cat04, cat05, time, value,
    cat01_metadata, cat02_metadata, cat03_metadata, cat04_metadata, cat05_metadata
FROM {{ source('estat_source', 'time_use_participant_average_2016') }}

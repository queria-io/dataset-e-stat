SELECT
    area_code,
    area_name,
    area_level,
    sex_code,
    sex,
    age_class_code,
    age_class,
    activity_group,
    activity_code,
    activity,
    participation_rate,
    population_thousands,
    source_url
FROM {{ ref('stg_time_use_participation_age') }}

SELECT
    year,
    area AS area_code,
    area_name,
    area_kind,
    prefecture_code,
    day_type_code,
    CASE day_type_code WHEN '1' THEN '週全体' WHEN '2' THEN '平日' WHEN '3' THEN '土曜日' WHEN '4' THEN '日曜日' END AS day_type,
    sex_code,
    CASE sex_code WHEN '0' THEN '総数' WHEN '1' THEN '男' WHEN '2' THEN '女' END AS sex,
    activity_code,
    activity,
    activity_category,
    is_subtotal,
    CAST(average_minutes AS INTEGER) AS average_minutes,
    CAST(participant_average_minutes AS INTEGER) AS participant_average_minutes,
    participation_rate,
    CAST(sample_size AS INTEGER) AS sample_size,
    CAST(population_thousands AS INTEGER) AS population_thousands
FROM {{ ref('stg_time_use_activity') }}
ORDER BY year, area_code, day_type_code, sex_code, activity_code

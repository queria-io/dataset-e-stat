{# 「コード_名前」のセルをコードと名前に分け、値を数にする。行動者率は、- が 0、... (標本が少なく集計していない) が NULL。
   推定人口が - (当てはまる人がいない) の行の行動者率も NULL。 #}
SELECT
    {{ time_use_file_area() }},
    {{ cell_code('sex') }} AS sex_code,
    {{ cell_name('sex') }} AS sex,
    {{ cell_code('employment_status') }} AS employment_status_code,
    {{ cell_name('employment_status') }} AS employment_status,
    {{ cell_code('age') }} AS age_class_code,
    {{ cell_name('age') }} AS age_class,
    label AS activity_group,
    {{ cell_code('item') }} AS activity_code,
    {{ cell_name('item') }} AS activity,
    CASE WHEN population <> '-' THEN {{ cell_number('value', 'DOUBLE') }} END AS participation_rate,
    {{ cell_number('population') }} AS population_thousands,
    source_url
FROM {{ ref('raw_time_use_participation_employment') }}

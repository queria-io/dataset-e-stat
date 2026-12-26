{# 「コード_名前」のセルをコードと名前に分け、値を数にする。 #}
SELECT
    {{ cell_code('area') }} AS area,
    {{ cell_name('area') }} AS area_name,
    CASE
        WHEN {{ cell_code('area') }} = '00' THEN 'national'
        WHEN length({{ cell_code('area') }}) = 2 THEN 'prefecture'
        ELSE 'city'
    END AS area_level,
    {{ cell_code('sex') }} AS sex_code,
    {{ cell_name('sex') }} AS sex,
    {{ cell_code('marital_status') }} AS marital_status_code,
    {{ cell_name('marital_status') }} AS marital_status,
    {{ cell_code('status') }} AS employment_status_code,
    {{ cell_name('status') }} AS employment_status,
    {{ cell_code('income') }} AS income_class_code,
    {{ cell_name('income') }} AS income_class,
    {{ cell_code('item') }} AS age_class_code,
    {{ cell_name('item') }} AS age_class,
    {{ cell_number('value') }} AS persons,
    source_url
FROM {{ ref('raw_employment_structure_income_age') }}

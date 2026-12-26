{# 「コード_名前」のセルをコードと名前に分け、値を数にする。「（再掲）」は他の区分の一部を合計し直したもの。 #}
WITH {{ census_file_areas(ref('raw_census_occupation_age')) }}

SELECT
    areas.area_code,
    areas.area_name,
    areas.area_level,
    areas.parent_area,
    {{ cell_code('sex') }} AS sex_code,
    {{ cell_name('sex') }} AS sex,
    {{ cell_code('occupation') }} AS occupation_code,
    {{ cell_name('occupation') }} AS occupation,
    {{ cell_code('item') }} AS age_class_code,
    {{ cell_name('item') }} AS age_class,
    {{ cell_number('value') }} AS employed_persons,
    source_url
FROM {{ ref('raw_census_occupation_age') }} AS cells
JOIN areas USING (area)

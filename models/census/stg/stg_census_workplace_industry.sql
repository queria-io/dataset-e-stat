{# 「コード_名前」のセルをコードと名前に分け、値を数にする。「（再掲）」は他の区分の一部を合計し直したもの。 #}
WITH {{ census_file_areas(ref('raw_census_workplace_industry')) }}

SELECT
    areas.area_code,
    areas.area_name,
    areas.area_level,
    areas.parent_area,
    {{ cell_code('sex') }} AS sex_code,
    {{ cell_name('sex') }} AS sex,
    {{ cell_code('age') }} AS age_class_code,
    {{ cell_name('age') }} AS age_class,
    {{ cell_code('item') }} AS industry_code,
    {{ cell_name('item') }} AS industry,
    {{ cell_number('value') }} AS employed_persons,
    source_url
FROM {{ ref('raw_census_workplace_industry') }} AS cells
JOIN areas USING (area)

{# 「コード_名前」のセルをコードと名前に分け、値を数にする。「（再掲）」は他の区分の一部を合計し直したもの。
   夜間人口と昼間人口の区分名は表ごとに少し違うので、人口の表 (第1-1表) の名前にそろえる。 #}
WITH {{ census_file_areas(ref('raw_census_daytime_age')) }}

SELECT
    areas.area_code,
    areas.area_name,
    areas.area_level,
    areas.parent_area,
    {{ cell_code('sex') }} AS sex_code,
    {{ cell_name('sex') }} AS sex,
    {{ cell_code('age') }} AS age_class_code,
    {{ cell_name('age') }} AS age_class,
    {{ cell_code('item') }} AS location_code,
    max({{ cell_name('item') }}) FILTER (WHERE label = 'population') AS location,
    max({{ cell_number('value') }}) FILTER (WHERE label = 'population') AS population,
    max({{ cell_number('value') }}) FILTER (WHERE label = 'employed_persons') AS employed_persons,
    max({{ cell_number('value') }}) FILTER (WHERE label = 'students') AS students,
    max(source_url) FILTER (WHERE label = 'population') AS source_url
FROM {{ ref('raw_census_daytime_age') }} AS cells
JOIN areas USING (area)
GROUP BY ALL

{# 産業 × 数え方 × 値の行を、地域 × 産業 × 経営組織ごとの 1 行にする。
   地域のコードは市区町村コード5桁に町丁・大字の12桁をつないだもの。市区町村の計の行は5桁だけ。
   該当の事業所が無い産業（原典が「-」）は取り込んでいないので、行が無い。
   男女別は全産業（AS）にだけある。 #}
SELECT
    {{ cell_code('area') }} AS area_code,
    city_code,
    city_name,
    town_name,
    CASE
        WHEN town_name IS NOT NULL THEN 'small_area'
        WHEN substr(city_code, 3, 1) = '1' AND city_name LIKE '%区' THEN 'ward'
        ELSE 'municipality'
    END AS area_level,
    {{ cell_code("split_part(item, '|', 1)") }} AS industry_code,
    {{ cell_name("split_part(item, '|', 1)") }} AS industry_name,
    {{ cell_code('organization') }} AS organization_code,
    CASE {{ cell_code('organization') }} WHEN '0' THEN '総数' WHEN '1' THEN '民営' END AS organization,
    coalesce(max({{ cell_number('value') }}) FILTER (WHERE split_part(item, '|', 2) = '事業所数'), 0) AS establishments,
    coalesce(max({{ cell_number('value') }}) FILTER (WHERE split_part(item, '|', 2) = '従業者数_男女計'), 0) AS employees,
    coalesce(max({{ cell_number('value') }}) FILTER (WHERE split_part(item, '|', 2) = '従業者数_男'), CASE WHEN any_value(starts_with(item, 'AS_')) THEN 0 END) AS male_employees,
    coalesce(max({{ cell_number('value') }}) FILTER (WHERE split_part(item, '|', 2) = '従業者数_女'), CASE WHEN any_value(starts_with(item, 'AS_')) THEN 0 END) AS female_employees,
    source_url
FROM {{ ref('raw_economic_census_small_area_industry') }}
GROUP BY ALL

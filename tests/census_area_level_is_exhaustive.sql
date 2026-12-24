-- census の area_level が全行に付いていることを検証する。
-- 結果が0行ならテスト成功。行が返る場合、想定していない桁数の area_code が現れている。
--
-- area_level は area_code の桁数（5=市区町村 / 9=町丁・字等 / 11=その内訳）から導いている。
-- 上流が別の桁数を配り始めると CASE がどれにも当たらず NULL が混ざるが、行数も値も
-- 変わらないので黙って通ってしまう。ここで落とす。

{% set census_marts = [
    'census_population_by_age_and_small_area',
    'census_population_by_age_and_small_area_2015',
    'census_households_by_family_type_and_small_area',
    'census_employed_persons_by_industry_and_small_area',
    'census_households_by_tenure_and_small_area',
    'census_households_by_size_and_small_area',
    'census_households_by_building_type_and_small_area',
    'census_households_by_economic_type_and_small_area',
    'census_population_by_age_and_small_area_2025',
    'census_households_by_family_type_and_small_area_2025',
    'census_households_by_tenure_and_small_area_2025',
    'census_households_by_size_and_small_area_2025',
    'census_households_by_building_type_and_small_area_2025'
] %}

{% for mart in census_marts %}
SELECT '{{ mart }}' AS model_name, area_code, LENGTH(area_code) AS area_length
FROM {{ ref(mart) }}
WHERE area_level IS NULL
{% if not loop.last %}UNION ALL{% endif %}
{% endfor %}

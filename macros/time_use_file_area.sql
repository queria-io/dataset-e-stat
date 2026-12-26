{# 社会生活基本調査の統計表ファイルの「地域区分」を、標準地域コード・名称・種類の 3 列にする。
   標準地域コードがあるのは全国と都道府県だけ。48 と 49 は全国を人口集中地区の内と外に分けたもの。 #}
{% macro time_use_file_area(column='area') %}
    CASE WHEN regexp_matches({{ column }}, '^([0-3][0-9]|4[0-7])_[^(]+$') THEN rpad({{ cell_code(column) }}, 5, '0') END AS area_code,
    regexp_replace({{ cell_name(column) }}, '\((14地域|11都市圏|都市階級)\)$', '') AS area_name,
    CASE
        WHEN {{ column }} LIKE '%(14地域)' THEN 'region'
        WHEN {{ column }} LIKE '%(11都市圏)' THEN 'metropolitan_area'
        WHEN {{ column }} LIKE '%(都市階級)' THEN 'city_size'
        WHEN {{ column }} LIKE '%人口集中地区%' THEN 'did'
        WHEN starts_with({{ column }}, '00_') THEN 'national'
        ELSE 'prefecture'
    END AS area_level
{%- endmacro %}

{# 令和7年国勢調査の移動人口の表で、5年前の常住地の区分を列に開く。

   原典の「-」は NULL で届く。該当者がいない(0人)ことを表し、0 とみなすと内訳の和が総数に
   一致する (tests/census_2025_previous_residence_is_consistent.sql) ので 0 にする。
   区の間の移動 (ward_split) だけは、区の無い地域では区分そのものが無いので NULL のままにする。 #}
{% macro e_stat_previous_residence_count(code) %}
COALESCE(MAX(value) FILTER (WHERE residence_code = '{{ code }}'), 0)
{%- endmacro %}

{% macro e_stat_previous_residence_ward_count(code) %}
CASE WHEN ANY_VALUE(has_wards) THEN {{ e_stat_previous_residence_count(code) }} END
{%- endmacro %}

{% macro e_stat_previous_residence_columns() %}
    {{ e_stat_previous_residence_count('0') }} AS population,
    {{ e_stat_previous_residence_count('001') }} AS population_same_address,
    {{ e_stat_previous_residence_count('00211') }} AS population_moved_within_city,
    {{ e_stat_previous_residence_ward_count('002111') }} AS population_moved_within_ward,
    {{ e_stat_previous_residence_ward_count('002112') }} AS population_moved_from_other_ward,
    {{ e_stat_previous_residence_count('00212') }} AS population_moved_from_same_prefecture,
    {{ e_stat_previous_residence_count('00213') }} AS population_moved_from_other_prefecture,
    {{ e_stat_previous_residence_count('0022') }} AS population_moved_from_abroad,
    {{ e_stat_previous_residence_count('003') }} AS population_previous_city_unknown,
    {{ e_stat_previous_residence_count('004') }} AS population_migration_status_unknown,
    {{ e_stat_previous_residence_count('0R1') }} AS in_migrants
{%- endmacro %}

{# 自区内・自市内他区の区分がある地域 (政令指定都市・特別区部とその区、それらを含む都道府県、全国) #}
{% macro e_stat_previous_residence_has_wards() %}
COALESCE(BOOL_OR(residence_code = '002111' AND value IS NOT NULL) OVER (PARTITION BY area), FALSE)
{%- endmacro %}

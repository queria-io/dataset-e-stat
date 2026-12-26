{# 統計表ファイルの「コード_名前」のセルを分ける。 #}
{% macro cell_code(column) %}split_part({{ column }}, '_', 1){% endmacro %}
{% macro cell_name(column) %}substr({{ column }}, strpos({{ column }}, '_') + 1){% endmacro %}

{# 統計表ファイルの値を数にする。- は該当数字なしなので 0、X (秘匿) と ... (集計していない) は NULL。 #}
{% macro cell_number(column, type='BIGINT') %}CASE {{ column }} WHEN '-' THEN 0 ELSE TRY_CAST({{ column }} AS {{ type }}) END{% endmacro %}

{# 令和2年国勢調査の統計表ファイルの地域。地域識別コードは a=全国・都道府県、1=政令指定都市・特別区部、
   2=市、3=町村、0=区。区の親は、同じ都道府県でコードが区以下の政令指定都市・特別区部のうち最も近いもの。 #}
{% macro census_file_areas(relation) %}
file_areas AS (
    SELECT DISTINCT area_kind, area, {{ cell_code('area') }} AS area_code, {{ cell_name('area') }} AS area_name
    FROM {{ relation }}
),

ward_parents AS (
    SELECT w.area, max(c.area_code) AS parent_area
    FROM file_areas AS w
    JOIN file_areas AS c ON substr(w.area_code, 1, 2) = substr(c.area_code, 1, 2) AND c.area_code <= w.area_code
    WHERE w.area_kind = '0' AND c.area_kind = '1'
    GROUP BY w.area
),

areas AS (
    SELECT
        a.area,
        a.area_code,
        a.area_name,
        CASE
            WHEN a.area_code = '00000' THEN 'national'
            WHEN a.area_kind = 'a' THEN 'prefecture'
            WHEN a.area_kind IN ('1', '2') THEN 'city'
            WHEN a.area_kind = '0' THEN 'ward'
            WHEN a.area_kind = '3' THEN 'town_village'
        END AS area_level,
        CASE
            WHEN a.area_code = '00000' THEN NULL
            WHEN a.area_kind = 'a' THEN '00000'
            WHEN a.area_kind = '0' THEN ward_parents.parent_area
            ELSE substr(a.area_code, 1, 2) || '000'
        END AS parent_area
    FROM file_areas AS a
    LEFT JOIN ward_parents USING (area)
)
{% endmacro %}

{# 令和7年国勢調査 小地域集計の CSV (pipelines/census_small_area_2025.py) を読む式。
   地域は「市区町村コード」と「町丁字コード」に分かれていて、つなぐと令和2年の area と同じ
   5桁・9桁・11桁の体系になる。市区町村の行は町丁字コードが - 。 #}
{% macro e_stat_census_2025_area_code() %}
市区町村コード || CASE WHEN 町丁字コード = '-' THEN '' ELSE 町丁字コード END
{% endmacro %}

{# 名称は令和2年の表と同じ「札幌市中央区円山」の形にする。市区町村名には政令指定都市の市の名前が付いている #}
{% macro e_stat_census_2025_area_name() %}
市区町村名
|| CASE WHEN "大字・町名" = '-' THEN '' ELSE "大字・町名" END
|| CASE WHEN "字・丁目名" = '-' THEN '' ELSE "字・丁目名" END
{% endmacro %}

{# 令和2年の表の cat02 と同じコード。知らない区分は NULL になり、テストで止まる。
   内訳の丁目がすべて別の町丁・字等に合算された町丁・字等は、秘匿処理が空のまま値だけ X なので、
   total (総数の列) を見て秘匿にする #}
{% macro e_stat_census_2025_cat02(total) %}
CASE CASE "{{ total }}" WHEN 'X' THEN '秘匿地域' ELSE 秘匿処理 END WHEN '' THEN '1' WHEN '合算地域あり' THEN '2' WHEN '秘匿地域' THEN '3' END
{% endmacro %}

{# - は該当なし (0)、X は秘匿 (NULL)。ほかの記号が現れたら CAST で止まる #}
{% macro e_stat_census_2025_value(column) %}
CASE "{{ column }}" WHEN '-' THEN 0 WHEN 'X' THEN NULL ELSE CAST("{{ column }}" AS DOUBLE) END
{% endmacro %}

{# 平均や1世帯当たりの値。人や世帯がいない地域の - は 0 ではなく NULL #}
{% macro e_stat_census_2025_average(column) %}
CASE WHEN "{{ column }}" NOT IN ('-', 'X') THEN CAST("{{ column }}" AS DOUBLE) END
{% endmacro %}

{# 横持ちの列を縦持ちにする。items は [item_code, 名称, 単位, 値の式] の一覧。
   item_code は令和2年の表と定義が同じ項目だけに付け、令和7年にしか無い項目は none (NULL) にする #}
{% macro e_stat_census_2025_items(relation, items, where='TRUE', total='一般世帯数_総数') %}
SELECT
    {{ e_stat_census_2025_area_code() }} AS area,
    {{ e_stat_census_2025_area_name() }} AS area_name,
    {{ e_stat_census_2025_cat02(total) }} AS cat02,
    UNNEST([
    {%- for code, name, unit, value in items %}
        {
            'item_code': {{ "'" ~ code ~ "'" if code else 'NULL::VARCHAR' }},
            'item_name': '{{ name }}',
            'item_order': {{ loop.index }},
            'unit': '{{ unit }}',
            'value': {{ value }}
        }{{ ',' if not loop.last }}
    {%- endfor %}
    ], recursive := true)
FROM {{ relation }}
WHERE {{ where }}
{% endmacro %}

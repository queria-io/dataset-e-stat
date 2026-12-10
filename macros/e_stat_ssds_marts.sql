{# SSDS の22表と、その元になる stg モデルの対応。

   表の名前は「分野の名前 + _by_ + 地域粒度 + _annual」で機械的に決まるので、組み合わせを
   書き下すのではなく組み立てる。22表を列挙する場所が増えるほど、表を1つ足したときに
   直し忘れる場所が増える。

   返すのは (mart のモデル名, 公開名, stg のモデル名) の並び。モデル名は公開名に
   スキーマ名を前置したもの (公開名からスキーマ名を外すマクロと対)。 #}
{% macro e_stat_ssds_marts() %}
    {% set categories = [
        ('population', 'population_and_households'), ('land', 'natural_environment'), ('economy', 'economic_base'),
        ('administration', 'administrative_base'), ('education', 'education'), ('labor', 'labor'),
        ('culture', 'culture_and_sports'), ('housing', 'housing'), ('health', 'health_and_medical_care'),
        ('welfare', 'welfare_and_social_security'), ('safety', 'safety')
    ] %}
    {% set levels = [('pref', 'prefecture'), ('municipal', 'city')] %}
    {% set triples = [] %}
    {% for level, unit in levels %}
        {% for domain, topic in categories %}
            {% set table = topic ~ '_by_' ~ unit ~ '_annual' %}
            {% do triples.append(
                ('social_demographic_statistics_' ~ table, table, 'stg_' ~ level ~ '_' ~ domain)
            ) %}
        {% endfor %}
    {% endfor %}
    {{ return(triples) }}
{% endmacro %}

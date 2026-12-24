{# 令和7年国勢調査 小地域集計 第3表。1 行が男女 1 区分で、年齢の区分が列に並ぶ。
   item_code は令和2年の表と同じで、総数・男・女の順に 0200 ずつずれる。令和2年に無い区分は NULL。
   ages は [令和2年の総数のコード, 元の列名, 名称, 下限, 上限, 区分の種類] #}
{% set ages = [
    [10, '総数', none, none, none, 'total'],
    [20, '0～4歳', '０～４歳', 0, 4, 'five_year'],
    [30, '5～9歳', '５～９歳', 5, 9, 'five_year'],
    [40, '10～14歳', '１０～１４歳', 10, 14, 'five_year'],
    [50, '15～19歳', '１５～１９歳', 15, 19, 'five_year'],
    [60, '20～24歳', '２０～２４歳', 20, 24, 'five_year'],
    [70, '25～29歳', '２５～２９歳', 25, 29, 'five_year'],
    [80, '30～34歳', '３０～３４歳', 30, 34, 'five_year'],
    [90, '35～39歳', '３５～３９歳', 35, 39, 'five_year'],
    [100, '40～44歳', '４０～４４歳', 40, 44, 'five_year'],
    [110, '45～49歳', '４５～４９歳', 45, 49, 'five_year'],
    [120, '50～54歳', '５０～５４歳', 50, 54, 'five_year'],
    [130, '55～59歳', '５５～５９歳', 55, 59, 'five_year'],
    [140, '60～64歳', '６０～６４歳', 60, 64, 'five_year'],
    [150, '65～69歳', '６５～６９歳', 65, 69, 'five_year'],
    [160, '70～74歳', '７０～７４歳', 70, 74, 'five_year'],
    [none, '75～79歳', '７５～７９歳', 75, 79, 'five_year'],
    [none, '80～84歳', '８０～８４歳', 80, 84, 'five_year'],
    [none, '85～89歳', '８５～８９歳', 85, 89, 'five_year'],
    [none, '90～94歳', '９０～９４歳', 90, 94, 'five_year'],
    [none, '95～99歳', '９５～９９歳', 95, 99, 'five_year'],
    [none, '100歳以上', '１００歳以上', 100, none, 'five_year'],
    [none, '年齢「不詳」', '年齢「不詳」', none, none, 'unknown'],
    [170, '（再掲）15歳未満', '１５歳未満', 0, 14, 'broad'],
    [180, '（再掲）15～64歳', '１５～６４歳', 15, 64, 'broad'],
    [190, '（再掲）65歳以上', '６５歳以上', 65, none, 'broad'],
    [200, '（再掲）75歳以上', '７５歳以上', 75, none, 'broad'],
    [none, '（再掲）85歳以上', '８５歳以上', 85, none, 'broad'],
    [none, '（再掲）20～69歳', '２０～６９歳', 20, 69, 'broad']
] %}

WITH ages AS (
    SELECT
        {{ e_stat_census_2025_area_code() }} AS area,
        {{ e_stat_census_2025_area_name() }} AS area_name,
        {{ e_stat_census_2025_cat02('人口_総数') }} AS cat02,
        CASE 男女 WHEN '総数' THEN 'total' WHEN '男' THEN 'male' WHEN '女' THEN 'female' END AS sex,
        CASE 男女 WHEN '総数' THEN 0 WHEN '男' THEN 200 WHEN '女' THEN 400 END AS sex_offset,
        UNNEST([
        {%- for code, column, name, age_from, age_to, age_level in ages %}
            {
                'item_code': {{ "LPAD(CAST(sex_offset + " ~ code ~ " AS VARCHAR), 4, '0')" if code else 'NULL' }},
                'age_class': {{ "'　' || 男女 || '" ~ name ~ "'" if name
                    else "CASE 男女 WHEN '総数' THEN '総数' ELSE 男女 || 'の総数' END || '、年齢「不詳」含む'" }},
                'age_order': {{ loop.index }},
                'age_from': {{ age_from if age_from is not none else 'NULL' }}::INTEGER,
                'age_to': {{ age_to if age_to is not none else 'NULL' }}::INTEGER,
                'age_level': '{{ age_level }}',
                'value': {{ e_stat_census_2025_value('人口_' ~ column) }}
            }{{ ',' if not loop.last }}
        {%- endfor %}
        ], recursive := true)
    FROM {{ ref('raw_census_2025_small_area_age') }}
)

SELECT * FROM ages
ORDER BY area, sex_offset, age_order

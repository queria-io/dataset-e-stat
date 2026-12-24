{# 令和7年国勢調査 小地域集計 第5-2表と、第5-1表の一般世帯人員 #}
{% set items = [
    ['0010', '一般世帯数（世帯人員６人以上含む）', '世帯', e_stat_census_2025_value('一般世帯数_総数')],
    ['0020', '　世帯人員１人', '世帯', e_stat_census_2025_value('一般世帯数_世帯人員が1人')],
    ['0030', '　世帯人員２人', '世帯', e_stat_census_2025_value('一般世帯数_世帯人員が2人')],
    ['0040', '　世帯人員３人', '世帯', e_stat_census_2025_value('一般世帯数_世帯人員が3人')],
    ['0050', '　世帯人員４人', '世帯', e_stat_census_2025_value('一般世帯数_世帯人員が4人')],
    ['0060', '　世帯人員５人', '世帯', e_stat_census_2025_value('一般世帯数_世帯人員が5人')],
    [none, '　世帯人員６人', '世帯', e_stat_census_2025_value('一般世帯数_世帯人員が6人')],
    [none, '　世帯人員７人以上', '世帯', e_stat_census_2025_value('一般世帯数_世帯人員が7人以上')],
    ['0080', '１世帯当り人員', '人／世帯', e_stat_census_2025_average('一般世帯の1世帯当たり人員')]
] %}
{% set members = [['0070', '一般世帯人員', '人', e_stat_census_2025_value('世帯人員_一般世帯')]] %}

SELECT * FROM ({{ e_stat_census_2025_items(ref('raw_census_2025_small_area_household_size'), items) }})
UNION ALL
SELECT * FROM ({{ e_stat_census_2025_items(ref('raw_census_2025_small_area_household_type'), members, total='世帯人員_総数') }})
ORDER BY area, item_order, item_code

{# 令和7年国勢調査 小地域集計 第8-1表。令和2年の表と同じく、内訳は主世帯の建て方 #}
{% set items = [
    ['0010', '主世帯数', '世帯', e_stat_census_2025_value('一般世帯数_うち主世帯')],
    ['0020', '一戸建', '世帯', e_stat_census_2025_value('一般世帯数_一戸建')],
    ['0030', '長屋建', '世帯', e_stat_census_2025_value('一般世帯数_長屋建')],
    ['0040', '共同住宅', '世帯', e_stat_census_2025_value('一般世帯数_共同住宅')],
    ['0050', '共同住宅１・２階建', '世帯', e_stat_census_2025_value('一般世帯数_共同住宅（1・2階建）')],
    ['0060', '共同住宅３～５階建', '世帯', e_stat_census_2025_value('一般世帯数_共同住宅（3～5階建）')],
    ['0070', '共同住宅６～１０階建', '世帯', e_stat_census_2025_value('一般世帯数_共同住宅（6～10階建）')],
    ['0080', '共同住宅１１階建以上', '世帯', e_stat_census_2025_value('一般世帯数_共同住宅（11階建以上）')],
    ['0090', 'その他', '世帯', e_stat_census_2025_value('一般世帯数_その他')]
] %}

SELECT * FROM ({{ e_stat_census_2025_items(ref('raw_census_2025_small_area_building_type'), items) }})
ORDER BY area, item_order

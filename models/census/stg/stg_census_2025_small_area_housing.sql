{# 令和7年国勢調査 小地域集計 第7-1表。住宅に住む一般世帯 = 主世帯 + 間借り #}
{% set items = [
    [none, '一般世帯総数', '世帯', e_stat_census_2025_value('一般世帯数_総数')],
    ['0010', '住宅に住む一般世帯', '世帯', e_stat_census_2025_value('一般世帯数_住宅に住む一般世帯')],
    [none, '主世帯', '世帯', e_stat_census_2025_value('一般世帯数_主世帯')],
    ['0020', '持ち家', '世帯', e_stat_census_2025_value('一般世帯数_持ち家')],
    [none, '公営・都市再生機構・公社の借家', '世帯', e_stat_census_2025_value('一般世帯数_公営・都市再生機構・公社の借家')],
    ['0030', '民営借家', '世帯', e_stat_census_2025_value('一般世帯数_民営の借家')],
    [none, '給与住宅', '世帯', e_stat_census_2025_value('一般世帯数_給与住宅')],
    [none, '間借り', '世帯', e_stat_census_2025_value('一般世帯数_間借り')],
    [none, '住宅以外に住む一般世帯', '世帯', e_stat_census_2025_value('一般世帯数_住宅以外に住む一般世帯')],
    [none, '住居の種類「不詳」', '世帯', e_stat_census_2025_value('一般世帯数_住居の種類「不詳」')]
] %}

SELECT * FROM ({{ e_stat_census_2025_items(ref('raw_census_2025_small_area_housing'), items) }})
ORDER BY area, item_order

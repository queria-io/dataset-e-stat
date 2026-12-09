{# 令和3年経済センサス‐活動調査 事業所に関する集計 産業横断的集計 事業所数、従業者数 第6-1表
   「産業(中分類)別民営事業所数、男女別従業者数、常用雇用者数、出向・派遣従業者数及び
   事業従事者数－全国、都道府県、市区町村」。
   取得時に表章項目を事業所数 (102-2021) と従業者数の男女計 (113-2021) に絞っている
   (pipelines/economic_census.py)。分類は cat01=産業(130)、area=地域(1,966)。

   value は原典の「-」(該当数字なし) が NULL で入る。2021年の表には秘匿 (X) も
   調査していないもの (･･･) も無く、NULL は「-」だけなので mart で 0 にする。 #}
SELECT
    area,
    area_metadata->>'$.name' AS area_name,
    {{ e_stat_economic_census_area_level('area', 'area_metadata') }} AS area_level,
    area_metadata->>'$.parent_code' AS parent_area,
    cat01,
    cat01_metadata->>'$.name' AS industry_name,
    TRY_CAST(cat01_metadata->>'$.level' AS INTEGER) AS industry_level,
    cat01_metadata->>'$.parent_code' AS parent_industry,
    tab,
    TRY_CAST(value AS DOUBLE) AS value
FROM {{ ref('raw_economic_census_industry_middle') }}

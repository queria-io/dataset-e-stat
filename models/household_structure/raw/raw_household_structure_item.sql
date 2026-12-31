{# 2024年全国家計構造調査 家計総合集計 収支項目 (細分類) 別 1世帯当たり1か月間の収入と支出 (0004039817)。
   tab=表章項目、cat01=世帯の種類、cat02=世帯区分、cat03=世帯主の性別、cat04=収支項目。
   tables.yml の api_params で全世帯・性別平均、全国と都道府県に絞って取る。 #}
SELECT
    tab, cat01, cat02, cat03, cat04, area, time, value,
    cat01_metadata, cat04_metadata, area_metadata
FROM {{ source('estat_source', 'household_structure_item') }}

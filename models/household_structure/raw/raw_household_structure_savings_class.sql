{# 2024年全国家計構造調査 所得資産集計 貯蓄現在高階級(20区分)別 世帯数分布と1世帯当たりの年間収入・資産・貯蓄・負債 (0004068049)。
   tab=表章項目、cat01=世帯の種類、cat02=世帯区分、cat03=世帯主の性別、cat04=貯蓄現在高階級。
   tables.yml の api_params で全世帯・性別平均に絞って取る。 #}
SELECT
    tab, cat01, cat02, cat03, cat04, area, time, value,
    cat01_metadata, cat04_metadata, area_metadata
FROM {{ source('estat_source', 'household_structure_savings_class') }}

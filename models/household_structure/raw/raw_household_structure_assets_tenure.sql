{# 2024年全国家計構造調査 所得資産集計 現住居の所有関係別 1世帯当たり資産現在高・負債現在高 (0004056055)。
   tab=表章項目、cat01=世帯の種類、cat02=世帯区分、cat03=住宅ローン残高の有無、cat04=資産・負債の種類、cat05=現住居の所有関係。
   tables.yml の api_params で全世帯・住宅ローン残高の平均に絞って取る。 #}
SELECT
    tab, cat01, cat02, cat03, cat04, cat05, area, time, value,
    cat01_metadata, cat04_metadata, cat05_metadata
FROM {{ source('estat_source', 'household_structure_assets_tenure') }}

{# 令和5年患者調査 都道府県編 第37表 受療率（人口10万対），入院－外来・施設の種類 × 傷病分類 × 都道府県別
   (0004026105)。cat01=傷病分類、cat02=都道府県（1=全国、2〜48=北海道〜沖縄）、cat03=入院－外来・施設の種類。
   統計表に時間軸は無い（調査年は令和5年＝2023年の1回分）。 #}
SELECT
    tab, cat01, cat02, cat03, value,
    cat01_metadata, cat02_metadata, cat03_metadata
FROM {{ source('estat_source', 'patient_survey_rate_by_disease_annual') }}

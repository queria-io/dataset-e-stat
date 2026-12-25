{# 令和5年患者調査 全国編 第58表 推計患者数・再来患者の平均診療間隔，入院－外来（初診－再来） × 傷病基本分類別
   (0004025951)。cat01=傷病基本分類、cat02=入院－外来（1=総数、2=入院、3=外来（総数）、4=外来（初診）、
   5=外来（再来）、6=平均診療間隔）。患者数の単位は千人、平均診療間隔は日。 #}
SELECT cat01, cat02, value, cat01_metadata
FROM {{ source('estat_source', 'patient_survey_patients_by_icd10') }}

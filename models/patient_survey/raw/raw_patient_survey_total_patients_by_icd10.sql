{# 令和5年患者調査 全国編 第160表 総患者数，傷病基本分類別 (0004026066)。cat01=傷病基本分類。単位は千人。
   第58表と傷病基本分類の並びは同じだが、cat01 の番号は違う。 #}
SELECT cat01, value, cat01_metadata
FROM {{ source('estat_source', 'patient_survey_total_patients_by_icd10') }}

-- patient_survey.patients_by_icd10_code が、原典の構造どおりに読めていることを検証する。
-- 結果が0行ならテスト成功。
--
-- 原典（令和5年患者調査 全国編 第58表・第160表）の傷病基本分類は 8,260区分。
-- 千人単位で小数1桁に丸めた値なので、足し上げは丸め誤差の分だけずれる。

WITH mart AS (
    SELECT * FROM {{ ref('patient_survey_patients_by_icd10_code') }}
),

total AS (
    SELECT * FROM {{ ref('stg_patient_survey_patients_by_icd10') }} WHERE icd10_code IS NULL
)

SELECT '傷病基本分類が 8,260 区分でない' AS violation, CAST(count(*) AS VARCHAR) AS detail
FROM mart HAVING count(*) <> 8260

UNION ALL

SELECT 'コードが一意でない', icd10_code FROM mart GROUP BY icd10_code HAVING count(*) > 1

UNION ALL

SELECT 'コードの形が想定と違う', icd10_code FROM mart
WHERE NOT regexp_matches(icd10_code, '^([A-Z][0-9]{2}(\.[0-9][a-z]?)?|F15[a-z]\.[0-9]|PA[0-9]{3})$')

UNION ALL

SELECT '名称が空', icd10_code FROM mart WHERE coalesce(disease_name, '') = ''

UNION ALL

SELECT '傷病の和が総数と3%を超えてずれる', m.measure
FROM (
    SELECT unnest(['patients', 'inpatients', 'outpatients']) AS measure,
        unnest([sum(patients_per_day), sum(inpatients_per_day), sum(outpatients_per_day)]) AS parts
    FROM mart
) AS m
JOIN (
    SELECT unnest(['patients', 'inpatients', 'outpatients']) AS measure,
        unnest([sum(patients_per_day), sum(inpatients_per_day), sum(outpatients_per_day)]) AS total
    FROM total
) AS t USING (measure)
WHERE t.total IS NULL OR m.parts IS NULL OR abs(m.parts - t.total) > t.total * 0.03

UNION ALL

SELECT '入院と外来の和が推計患者数と200人を超えてずれる', icd10_code
FROM mart
WHERE abs(patients_per_day - coalesce(inpatients_per_day, 0) - coalesce(outpatients_per_day, 0)) > 200

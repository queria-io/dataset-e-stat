{# 傷病基本分類 1 つを 1 行にし、総患者数と推計患者数を並べる。

   原典の名前は「E119    ２型…」のように、小数点の無いコードと名称がつながっている。コードは
   code.icd10_categories と同じ書き方（E11.9）に直す。精神刺激薬（F15）だけは細分の英小文字が
   3桁分類に付くので、F150a を F15a.0 にする。PA で始まるコードは患者調査の独自の区分なので、
   原文のままにする。患者数は千人単位で小数1桁までの公表値を、人に直す。
   原典の「-」（該当なし）は raw の時点で NULL になる。 #}
WITH cells AS (
    SELECT cat01_metadata->>'$.name' AS label, 'p' || cat02 AS measure, value
    FROM {{ ref('raw_patient_survey_patients_by_icd10') }}
    UNION ALL
    SELECT cat01_metadata->>'$.name', 'total', value
    FROM {{ ref('raw_patient_survey_total_patients_by_icd10') }}
),

labeled AS (
    SELECT
        regexp_extract(label, '^([A-Z]+[0-9]+[a-z]?)[ 　]', 1) AS source_code,
        regexp_replace(label, '^[A-Z]+[0-9]+[a-z]?[ 　]+', '') AS disease_name,
        measure,
        value
    FROM cells
)

SELECT
    CASE
        WHEN source_code LIKE 'PA%' THEN source_code
        WHEN regexp_matches(source_code, '^F15[0-9][a-z]$')
            THEN 'F15' || source_code[5] || '.' || source_code[4]
        WHEN length(source_code) > 3 THEN source_code[1:3] || '.' || source_code[4:]
        WHEN source_code <> '' THEN source_code
    END AS icd10_code,
    CASE WHEN source_code <> '' AND source_code NOT LIKE 'PA%' THEN source_code[1:3] END AS category_code,
    {# 2表で全角・半角の違う名称があるので、第58表の名称を使う #}
    coalesce(any_value(disease_name) FILTER (WHERE measure = 'p1'), any_value(disease_name)) AS disease_name,
    {% for measure, column in [('total', 'total_patients'), ('p1', 'patients_per_day'), ('p2', 'inpatients_per_day'), ('p3', 'outpatients_per_day'), ('p4', 'first_visit_outpatients_per_day'), ('p5', 'return_visit_outpatients_per_day')] -%}
    CAST(round(max(value) FILTER (WHERE measure = '{{ measure }}') * 1000) AS BIGINT) AS {{ column }},
    {% endfor -%}
    max(value) FILTER (WHERE measure = 'p6') AS average_visit_interval_days
FROM labeled
GROUP BY source_code

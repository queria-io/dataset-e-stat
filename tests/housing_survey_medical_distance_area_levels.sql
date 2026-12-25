{# 地域の粒度が、全国 1・都道府県 47・21大都市 21 であること。メタ情報の level の振り方が変わったら落ちる。 #}
WITH t AS (
    SELECT area_level, COUNT(DISTINCT area_code) AS areas
    FROM {{ ref('housing_survey_households_by_household_type_and_medical_distance') }}
    GROUP BY area_level
)

SELECT *
FROM (VALUES ('national', 1), ('prefecture', 47), ('municipality', 21)) AS expected (area_level, areas)
LEFT JOIN t USING (area_level, areas)
WHERE t.area_level IS NULL

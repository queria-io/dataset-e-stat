-- 令和2年国勢調査の従業地・職業の 4 表の整合を検証する。結果が0行ならテスト成功。
--
-- 1. 全国の夜間人口・就業者数・通学者数が原典の値に一致し、地域 × 男女 × 年齢 × 区分が一意
-- 2. 総数 = 男 + 女、年齢の総数 = 年齢階級の和
-- 3. 従業地の産業別の就業者数の総数が、昼間人口の表の15歳以上の就業者数に一致する（全国・都道府県・市区町村）
-- 4. 小地域の表の市区町村の行が、市区町村の表の職業別就業者数に一致する
--
-- 元表は手元でだけ取り込む (load_local.py census_workplace)。元表が無いカタログでは検査しない。

{% if local_source_loaded('census_daytime_age') and local_source_loaded('census_small_area_occupation') %}
WITH daytime AS (
    SELECT * FROM {{ ref('census_daytime_population_by_age_and_city') }}
)

SELECT 'national' AS check_name, concat_ws(',', population, employed_persons, students) AS actual
FROM daytime
WHERE area_code = '00000' AND sex_code = '0' AND age_class_code = '00' AND location_code IN ('0', '1')
    AND concat_ws(',', population, employed_persons, students) <> '126146099,57643398,13972648'

UNION ALL
SELECT 'duplicate ' || concat_ws(' ', area_code, sex_code, age_class_code, location_code), count(*)::VARCHAR
FROM daytime
GROUP BY area_code, sex_code, age_class_code, location_code
HAVING count(*) > 1

UNION ALL
SELECT 'sex ' || concat_ws(' ', area_code, age_class_code, location_code), NULL
FROM daytime
GROUP BY area_code, age_class_code, location_code
HAVING sum(population) FILTER (WHERE sex_code = '0') <> sum(population) FILTER (WHERE sex_code <> '0')

UNION ALL
SELECT 'age ' || concat_ws(' ', area_code, sex_code, location_code), NULL
FROM daytime
GROUP BY area_code, sex_code, location_code
HAVING sum(population) FILTER (WHERE age_class_code = '00') <> sum(population) FILTER (WHERE age_class_code BETWEEN '01' AND '19')

UNION ALL
SELECT 'workplace ' || concat_ws(' ', w.area_code, w.sex_code), concat_ws(',', w.employed_persons, d.employed_persons)
FROM {{ ref('census_employed_persons_by_industry_and_workplace_city') }} AS w
JOIN (
    SELECT area_code, sex_code, sum(employed_persons) AS employed_persons
    FROM daytime
    WHERE location_code = '1' AND age_class_code BETWEEN '02' AND '19'
    GROUP BY area_code, sex_code
) AS d USING (area_code, sex_code)
WHERE w.age_class_code = '00' AND w.industry_code = '0' AND w.employed_persons IS DISTINCT FROM d.employed_persons

UNION ALL
SELECT 'occupation ' || concat_ws(' ', s.area_code, s.occupation_code), concat_ws(',', s.employed_persons, c.employed_persons)
FROM {{ ref('census_employed_persons_by_occupation_and_small_area') }} AS s
LEFT JOIN {{ ref('census_employed_persons_by_occupation_and_city') }} AS c
    ON c.area_code = s.area_code AND c.occupation_code = s.occupation_code AND c.sex_code = '0' AND c.age_class_code = '00'
WHERE s.area_level = 'municipality' AND s.employed_persons IS DISTINCT FROM c.employed_persons
{% else %}
SELECT NULL::VARCHAR AS check_name, NULL::VARCHAR AS actual
WHERE FALSE
{% endif %}

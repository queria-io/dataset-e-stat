-- business_register の mart が、原典の構造どおりに読めていることを検証する。
-- 結果が0行ならテスト成功。
--
-- 1. 収録年がそろっている（2022・2023年）
-- 2. キー（年・地域・産業・経営組織）が一意で、地域の粒度と値が全行で決まる
-- 3. 年ごとに 全国1・都道府県47・市町村と特別区部1,719・区198 の地域がある
-- 4. 地域: 全国の値は都道府県の和にも、市・町村・特別区部の和にも一致し、政令指定都市・特別区部の値は
--    区の和に一致する（実測で全産業・全経営組織ちょうど）
-- 5. 産業: AS = AR + S、CR = 大分類 C〜R の和。経営組織: 総数 = 民営 + 国、地方公共団体、
--    法人 = 会社 + 会社以外の法人（実測で全行ちょうど）。産業や経営組織が分からない事業所は上位の区分に
--    だけ入るので、AB + CR と AR、個人 + 法人 + 法人でない団体と民営、内訳と大分類は「内訳の和 ≦ 上位」を確かめる
--
-- 元表は手元でだけ取り込む (load_local.py business_register)。元表が無いカタログ
-- (CI でまだ公開していないとき) では 0 行の表になるので検査しない。

{% if local_source_loaded('business_register_establishment') %}
WITH t AS (
    SELECT * FROM {{ ref('business_register_trial_establishments_by_city_and_industry_annual') }}
),

years AS (
    SELECT 'years' AS check_name,
        string_agg(DISTINCT year::VARCHAR, ',' ORDER BY year::VARCHAR) AS actual,
        '2022,2023' AS expected
    FROM t
),

duplicates AS (
    SELECT 'duplicate ' || year || ' ' || area_code || ' ' || industry_code || ' ' || organization_code AS check_name,
        count(*)::VARCHAR AS actual, '1' AS expected
    FROM t
    GROUP BY year, area_code, industry_code, organization_code
    HAVING count(*) > 1
),

nulls AS (
    SELECT 'null rows ' || year AS check_name, count(*)::VARCHAR AS actual, '0' AS expected
    FROM t
    WHERE area_level IS NULL OR (parent_area IS NULL AND area_level <> 'national')
        OR (parent_industry IS NULL AND industry_code <> 'AS')
        OR establishments IS NULL OR employees IS NULL OR regular_employees IS NULL OR source_url IS NULL
    GROUP BY year
),

areas AS (
    SELECT 'areas ' || year AS check_name,
        concat_ws(',',
            count(DISTINCT area_code) FILTER (WHERE area_level = 'national'),
            count(DISTINCT area_code) FILTER (WHERE area_level = 'prefecture'),
            count(DISTINCT area_code) FILTER (WHERE area_level = 'municipality'),
            count(DISTINCT area_code) FILTER (WHERE area_level = 'ward')) AS actual,
        '1,47,1719,198' AS expected
    FROM t
    GROUP BY year
),

{% set measures = ['establishments', 'employees', 'regular_employees'] %}
-- 親の値と、親を同じくする子の和。区分は 地域・産業・経営組織のどれか 1 つだけを動かす
area_sums AS (
    SELECT 'area ' || p.area_level || ' ' || p.year || ' ' || p.area_code || ' ' || p.industry_code || ' ' || p.organization_code AS check_name,
        concat_ws(',', {% for m in measures %}c.{{ m }}{{ ',' if not loop.last }}{% endfor %}) AS actual,
        concat_ws(',', {% for m in measures %}p.{{ m }}{{ ',' if not loop.last }}{% endfor %}) AS expected
    FROM t p
    JOIN (
        SELECT year, parent_area, industry_code, organization_code,
            {% for m in measures %}sum({{ m }}) AS {{ m }}{{ ',' if not loop.last }}{% endfor %}
        FROM t
        GROUP BY year, parent_area, industry_code, organization_code
    ) c ON c.year = p.year AND c.parent_area = p.area_code
        AND c.industry_code = p.industry_code AND c.organization_code = p.organization_code
),

municipality_sums AS (
    SELECT 'area municipalities ' || year || ' ' || industry_code || ' ' || organization_code AS check_name,
        sum(establishments) FILTER (WHERE area_level = 'municipality')::VARCHAR AS actual,
        max(establishments) FILTER (WHERE area_level = 'national')::VARCHAR AS expected
    FROM t
    GROUP BY year, industry_code, organization_code
),

groups AS (
    SELECT year, area_code,
        {% for m in measures %}
        {% for code in ['AS', 'AR', 'S', 'AB', 'CR'] %}
        max({{ m }}) FILTER (WHERE industry_code = '{{ code }}' AND organization_code = '0') AS {{ m }}_{{ code | lower }},
        {% endfor %}
        sum({{ m }}) FILTER (WHERE industry_level = 2 AND industry_code <> 'S' AND organization_code = '0') AS {{ m }}_divisions,
        {% for code in ['0', '1', '2', '11', '12', '13', '121', '122'] %}
        max({{ m }}) FILTER (WHERE organization_code = '{{ code }}' AND industry_code = 'AS') AS {{ m }}_o{{ code }}{{ ',' if not loop.last }}
        {% endfor %}
        {{ ',' if not loop.last }}
        {% endfor %}
    FROM t
    GROUP BY year, area_code
),

identities AS (
    {% for m in measures %}
    SELECT 'identity {{ m }} ' || year || ' ' || area_code AS check_name,
        concat_ws(',', {{ m }}_ar + {{ m }}_s, {{ m }}_divisions, {{ m }}_o1 + {{ m }}_o2, {{ m }}_o121 + {{ m }}_o122) AS actual,
        concat_ws(',', {{ m }}_as, {{ m }}_cr, {{ m }}_o0, {{ m }}_o12) AS expected
    FROM groups
    UNION ALL
    SELECT 'upper bound {{ m }} ' || year || ' ' || area_code,
        concat_ws(',', {{ m }}_ab + {{ m }}_cr, {{ m }}_o11 + {{ m }}_o12 + {{ m }}_o13),
        concat_ws(',', {{ m }}_ar, {{ m }}_o1)
    FROM groups
    WHERE {{ m }}_ab + {{ m }}_cr > {{ m }}_ar OR {{ m }}_o11 + {{ m }}_o12 + {{ m }}_o13 > {{ m }}_o1
    {{ 'UNION ALL' if not loop.last }}
    {% endfor %}
),

subdivisions AS (
    SELECT 'subdivisions ' || p.year || ' ' || p.area_code || ' ' || p.industry_code || ' ' || p.organization_code AS check_name,
        c.establishments::VARCHAR AS actual, p.establishments::VARCHAR AS expected
    FROM t p
    JOIN (
        SELECT year, area_code, parent_industry, organization_code, sum(establishments) AS establishments
        FROM t
        WHERE industry_level = 3
        GROUP BY year, area_code, parent_industry, organization_code
    ) c ON c.year = p.year AND c.area_code = p.area_code
        AND c.parent_industry = p.industry_code AND c.organization_code = p.organization_code
    WHERE c.establishments > p.establishments
)

SELECT * FROM years WHERE actual IS DISTINCT FROM expected
UNION ALL SELECT * FROM duplicates
UNION ALL SELECT * FROM nulls
UNION ALL SELECT * FROM areas WHERE actual IS DISTINCT FROM expected
UNION ALL SELECT * FROM area_sums WHERE actual IS DISTINCT FROM expected
UNION ALL SELECT * FROM municipality_sums WHERE actual IS DISTINCT FROM expected
UNION ALL SELECT * FROM identities WHERE actual IS DISTINCT FROM expected
UNION ALL SELECT * FROM subdivisions
{% else %}
SELECT NULL::VARCHAR AS check_name, NULL::VARCHAR AS actual, NULL::VARCHAR AS expected
WHERE FALSE
{% endif %}

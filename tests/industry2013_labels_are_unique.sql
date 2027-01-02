-- 2013年改定の中分類99件・細分類1,460件を、名称からも区別できることを確かめる。
SELECT count(*) AS rows_in_register
FROM {{ ref('code_industry2013') }}
HAVING count(*) <> 1559
    OR count(DISTINCT id) <> 1559
    OR count(DISTINCT nullif(trim(title), '')) <> 1559
    OR count(*) FILTER (WHERE regexp_full_match(id, '[0-9]{2}')) <> 99
    OR count(*) FILTER (WHERE regexp_full_match(id, '[0-9]{4}')) <> 1460

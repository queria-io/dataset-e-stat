{# 受療率（人口10万対）を 傷病分類 × 都道府県 × 入院－外来・施設の種類 の1行にする。

   cat02 の都道府県は 1=全国、2〜48=北海道〜沖縄で、JIS の都道府県コードは cat02 - 1。
   cat01 の傷病分類は、総数・大分類（名前が「１　感染症及び寄生虫症」の形）・再掲（大分類の
   名前に「(…（再掲）)」が付く）が同じ軸に並ぶ。再掲は大分類の内訳の一部で、大分類に
   含まれるので、足し上げるときは disease_kind で絞る。
   原典の「-」（該当なし）と「･」（調査していない区分）は raw の時点で NULL になる。 #}
WITH base AS (
    SELECT
        cat01 AS disease_code,
        cat01_metadata->>'$.name' AS disease_label,
        CASE WHEN cat02 = '1' THEN '00' ELSE lpad(CAST(CAST(cat02 AS INTEGER) - 1 AS VARCHAR), 2, '0') END
            AS prefecture_code,
        cat02_metadata->>'$.name' AS prefecture_name,
        cat03 AS care_code,
        cat03_metadata->>'$.name' AS care_label,
        value AS rate_per_100k
    FROM {{ ref('raw_patient_survey_rate_by_disease_annual') }}
),

parsed AS (
    SELECT
        *,
        CASE
            WHEN disease_label = '総数' THEN 'total'
            WHEN disease_label LIKE '%（再掲）)' THEN 'reentry'
            ELSE 'chapter'
        END AS disease_kind,
        TRY_CAST(translate(regexp_extract(disease_label, '^([０-９]+)', 1), '０１２３４５６７８９', '0123456789') AS INTEGER)
            AS chapter_no,
        regexp_extract(disease_label, '^[０-９]+　([^(]+)', 1) AS chapter_name,
        regexp_replace(regexp_extract(disease_label, '\((.+)（再掲）\)$', 1), '^（(.*)）$', '\1') AS reentry_name
    FROM base
)

SELECT
    disease_code,
    disease_kind,
    chapter_no,
    CASE disease_kind WHEN 'total' THEN '総数' ELSE chapter_name END AS chapter_name,
    CASE disease_kind WHEN 'total' THEN '総数' WHEN 'chapter' THEN chapter_name ELSE reentry_name END AS disease_name,
    prefecture_code,
    prefecture_name,
    care_code,
    regexp_extract(care_label, '^(入院|外来)', 1) AS care_type,
    regexp_extract(care_label, '（(.+)）', 1) AS facility_type,
    2023 AS year,
    rate_per_100k
FROM parsed

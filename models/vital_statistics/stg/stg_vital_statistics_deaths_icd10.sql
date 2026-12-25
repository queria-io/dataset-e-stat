{# 死因基本分類別の死亡数を、年 × 分類の階層 × コードの1行にする。

   原典の死因の名前は「E10_１型…糖尿病」（コード付き）、「糖尿病(E10-E14)」（中間分類）、
   「第4章　…（E00-E90）」（章）の形。cat02 の先頭2桁は章の番号。

   ICD-10 の改正で名前や中身が変わったコードは「(2016年以前)」「(2017年以降)」「(2017年廃止)」
   「(2017年より変更)」などの注記付きで、同じコードが別の行に分かれる。注記からその行が使われる年の
   範囲を読み、年ごとに当てはまる名前を選んで1行にまとめる。当てはまる行の無い年は、
   死亡数が0なら持たない。原典の「-」（計数のない場合）は 0 にする。 #}
WITH cells AS (
    SELECT DISTINCT
        CAST(time[1:4] AS INTEGER) AS year,
        cat01 AS sex_code,
        cat02 AS cause_code,
        cat02_metadata->>'$.name' AS label,
        value
    FROM {{ ref('raw_vital_statistics_deaths_icd10') }}
),

labeled AS (
    SELECT
        *,
        {# 発生場所の細分は「W01__0_家（庭）」と書く年と「W01.0_…」と書く年があるので、W01.0 にそろえる #}
        replace(regexp_extract(label, '^([A-Z][0-9]{2}(?:\.[0-9]+[A-Za-z]?|__[0-9])?)_', 1), '__', '.') AS code,
        TRY_CAST(cause_code[1:2] AS INTEGER) AS chapter_no,
        regexp_extract(label, '\(([0-9]{4})年[^()]*\)', 1) AS changed_year,
        regexp_extract(label, '\([0-9]{4}年(以前|以降|[^()]*)\)', 1) AS change_kind,
        trim(regexp_replace(
            regexp_replace(label, '\([0-9]{4}年[^()]*\)', ''),
            '^[A-Z][0-9]{2}(\.[0-9]+[A-Za-z]?|__[0-9])?_|^第[0-9]+章　|[(（][A-Z][0-9]{2}([-－,][A-Z][0-9]{2})*[)）]$', '', 'g'
        )) AS cause_name
    FROM cells
),

coded AS (
    SELECT
        year,
        sex_code,
        value,
        cause_name,
        CASE
            WHEN label = '総数' THEN 'total'
            WHEN label LIKE '第%章　%' THEN 'chapter'
            WHEN code = '' THEN 'block'
            WHEN length(code) = 3 THEN 'category'
            WHEN length(code) = 5 THEN 'subcategory'
            ELSE 'detail'
        END AS level,
        ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI',
            'XVII', 'XVIII', 'XIX', 'XX', 'XXI', 'XXII'][nullif(chapter_no, 0)] AS chapter_code,
        CASE
            WHEN code <> '' THEN code
            WHEN label = '総数' THEN 'total'
            WHEN label NOT LIKE '第%章　%'
                THEN replace(regexp_extract(label, '[(（]([A-Z][0-9]{2}([-－,][A-Z][0-9]{2})*)[)）]$', 1), '－', '-')
        END AS label_code,
        CASE
            WHEN changed_year = '' THEN TRUE
            WHEN change_kind = '以前' THEN year <= CAST(changed_year AS INTEGER)
            WHEN change_kind = '以降' THEN year >= CAST(changed_year AS INTEGER)
            ELSE year < CAST(changed_year AS INTEGER)
        END AS is_in_use,
        changed_year <> '' AS is_noted
    FROM labeled
)

SELECT
    year,
    level,
    {# code.icd10_categories は、3桁分類が1つだけの中間分類を B99-B99 と書く #}
    CASE
        WHEN level = 'chapter' THEN chapter_code
        WHEN level = 'block' AND length(label_code) = 3 THEN label_code || '-' || label_code
        ELSE label_code
    END AS icd10_code,
    CASE WHEN level IN ('category', 'subcategory', 'detail') THEN label_code[1:3] END AS category_code,
    chapter_code,
    arg_max(cause_name, (is_in_use, is_noted)) AS cause_name,
    CAST(coalesce(sum(value), 0) AS BIGINT) AS deaths,
    CAST(coalesce(sum(value) FILTER (WHERE sex_code = '00110'), 0) AS BIGINT) AS deaths_male,
    CAST(coalesce(sum(value) FILTER (WHERE sex_code = '00120'), 0) AS BIGINT) AS deaths_female
FROM coded
GROUP BY year, level, label_code, chapter_code
HAVING bool_or(is_in_use) OR coalesce(sum(value), 0) > 0

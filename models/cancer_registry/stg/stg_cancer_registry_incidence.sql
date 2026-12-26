{# 年齢階級の「0-4歳」「100歳以上」「不詳」を下限と上限の歳にする。不詳はどちらも NULL #}
SELECT
    year,
    site_code,
    site,
    sex,
    area AS area_code,
    area_name,
    CASE WHEN area <> '00000' THEN left(area, 2) END AS prefecture_code,
    TRY_CAST(regexp_extract(age_class, '^(\d+)', 1) AS INTEGER) AS age_from,
    TRY_CAST(regexp_extract(age_class, '-(\d+)歳$', 1) AS INTEGER) AS age_to,
    new_cases,
    source_sha256
FROM {{ ref('raw_cancer_registry_incidence') }}

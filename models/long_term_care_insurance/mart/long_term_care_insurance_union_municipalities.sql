-- 広域連合・一部事務組合を構成する市町村 (seeds/long_term_care_insurance_union_members.csv)。
-- 原典に構成市町村は無いので、最新年度の時点で手で持つ。正しさは
-- tests/long_term_care_insurance_union_members_is_exhaustive.sql が最新年度の保険者の一覧と
-- 突き合わせて押さえる。
SELECT
    u.insurer_name,
    m.prefecture_code,
    m.prefecture,
    u.area_code,
    m.name AS city_and_county
FROM {{ ref('long_term_care_insurance_union_members') }} u
LEFT JOIN {{ ref('current_area') }} m ON m.area_code = u.area_code

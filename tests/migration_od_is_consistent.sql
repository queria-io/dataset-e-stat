-- 参考表の転出先別 (migration_movers_by_destination_city_annual) と転入元別
-- (migration_movers_by_origin_city_annual) が、原典の集計構造どおりに読めていることを検証する。
-- 結果が0行ならテスト成功。
--
-- 前住地と現住地のどちらが cat01 に入るかは表ごとに書いている (migration_od_sources)。
-- 向きを取り違えると、行数も値もそのままで前住地と現住地が入れ替わる。足し算で押さえる。
--
-- 1) 相手の地域の階層が足し上がる。都道府県 + その他の県 = 総数、市区町村 + その他の
--    市町村 = 都道府県、区 + その他の区 = 政令指定都市・東京都特別区部。年齢・男女の
--    区分ごとに成り立つ (2024年の転出先別で1のずれも無い、実測)。
--    年の途中で市区町村の廃置分合や政令指定都市への移行があると、内訳の和が上位より
--    少なくなる。2012年の熊本市 (4月に区を設置。1〜3月の移動は区に入らない) と、
--    2014年の栃木市 (4月に岩舟町を編入。編入前の岩舟町への移動は、自市への行が無いので
--    県の内訳に入らない) がこれに当たる。そのため内訳の和が上位を超えるときだけ落とす。
-- 2) 相手の地域の総数が migration_movers_by_city_annual の転出者数 (転出先別) または転入者数
--    (転入元別) と一致する (2017・2018・2024年の5地域で実測)。向きを取り違えると、
--    転出者数と転入者数が入れ替わってここで落ちる。
-- 3) 表の主の地域が毎年そろう。都道府県47と、区のある政令指定都市・東京都特別区部の
--    区の和が市を超えない。1) と同じ理由で、区を設置した年は区の和が市より少ない。
-- 4) 粒度がどの行にも付く。原典が名称や level を変えると NULL になる。

-- 元表が揃っていないカタログ (手元で取り込む前) では検査しない。0 行の表を検査して落とすと
-- 他のテーブルの更新まで止まるため。
-- depends_on: {{ ref('migration_movers_by_city_annual') }}
{% if migration_od_sources_loaded() %}
{#- 手元の load は対象のモデルだけをビルドするので、migration_movers_by_city_annual がカタログに無い。
    そのときは 2) を飛ばし、毎日の Sync (全体のビルド) で検査する -#}
{% set migration = load_relation(ref('migration_movers_by_city_annual')) if execute else none %}
{% set tables = [
    ('migration_movers_by_destination_city_annual', 'origin', 'destination', 'outflow'),
    ('migration_movers_by_origin_city_annual', 'destination', 'origin', 'inflow'),
] %}
{% for model, subj, other, measure in tables %}
{% if not loop.first %}UNION ALL{% endif %}
(
WITH t AS (
    SELECT year, {{ subj }}_code AS subj, {{ subj }}_level AS subj_level,
        {{ subj }}_parent AS subj_parent,
        {{ other }}_code AS code, {{ other }}_level AS level, {{ other }}_parent AS parent,
        sex_code, age_code, nationality_code, movers
    FROM {{ ref(model) }}
),

-- 1) 相手の地域の階層
children AS (
    SELECT year, subj, sex_code, age_code,
        CASE WHEN level IN ('prefecture', 'other_prefectures') THEN '00005' ELSE parent END AS up,
        SUM(movers) AS s
    FROM t
    WHERE level IN ('prefecture', 'other_prefectures', 'municipality', 'other_municipalities',
        'ward', 'other_wards')
    GROUP BY ALL
),

hierarchy AS (
    SELECT '{{ model }}: 相手の地域の内訳の和が上位を超える' AS failure,
        c.year, c.subj AS area_code, c.up AS detail, c.s AS got, p.movers AS expected
    FROM children c
    LEFT JOIN t p ON p.year = c.year AND p.subj = c.subj AND p.sex_code = c.sex_code
        AND p.age_code = c.age_code AND p.code = c.up
    WHERE COALESCE(p.movers, -1) < c.s
),

-- 2) 総数が migration_movers_by_city_annual と一致する
totals AS (
    SELECT '{{ model }}: 総数が migration_movers_by_city_annual の {{ measure }} と違う' AS failure,
        t.year, t.subj AS area_code, t.sex_code AS detail, t.movers AS got, m.{{ measure }} AS expected
    FROM t
{% if migration is not none %}
    LEFT JOIN {{ migration }} m
        ON m.year = t.year AND m.area_code = t.subj AND m.sex_code = t.sex_code
        AND m.nationality_code = t.nationality_code
    WHERE t.code = '00005' AND t.age_code = '000'
        AND COALESCE(m.{{ measure }}, -1) <> t.movers
{% else %}
    CROSS JOIN (SELECT NULL::BIGINT AS {{ measure }}) m
    WHERE FALSE
{% endif %}
),

-- 3) 表の主の地域
subjects AS (
    SELECT year,
        COUNT(DISTINCT subj) FILTER (WHERE subj_level = 'prefecture') AS prefectures,
        COUNT(DISTINCT subj) FILTER (WHERE subj_level = 'ward') AS wards
    FROM t
    GROUP BY year
),

coverage AS (
    SELECT '{{ model }}: 表の主の地域が欠けている' AS failure,
        year, NULL AS area_code, CAST(wards AS VARCHAR) AS detail, prefectures AS got, 47 AS expected
    FROM subjects
    WHERE prefectures <> 47 OR wards < 190
),

ward_sum AS (
    SELECT year, subj_parent AS city, sex_code, age_code, SUM(movers) AS s
    FROM t
    WHERE subj_level = 'ward' AND code = '00005'
    GROUP BY ALL
),

wards AS (
    SELECT '{{ model }}: 表の主の区の和が市を超える' AS failure,
        w.year, w.city AS area_code, w.age_code AS detail, w.s AS got, c.movers AS expected
    FROM ward_sum w
    LEFT JOIN t c ON c.year = w.year AND c.subj = w.city AND c.code = '00005'
        AND c.sex_code = w.sex_code AND c.age_code = w.age_code
    WHERE COALESCE(c.movers, -1) < w.s
),

-- 4) 粒度
levels AS (
    SELECT '{{ model }}: 粒度が決まらない地域がある' AS failure,
        year, subj AS area_code, code AS detail, NULL AS got, NULL AS expected
    FROM t
    WHERE subj_level IS NULL OR level IS NULL
)

SELECT * FROM hierarchy
UNION ALL SELECT * FROM totals
UNION ALL SELECT * FROM coverage
UNION ALL SELECT * FROM wards
UNION ALL SELECT * FROM levels
)
{% endfor %}
{% else %}
SELECT NULL AS failure WHERE FALSE
{% endif %}

{# 社会生活基本調査の生活時間 (time_use.average_time_by_activity_and_prefecture) の検査。
   結果が0行ならテスト成功。

   調査年ごとに軸の持ち方とコードが違う表をそろえて積むので、対応表がずれたら落ちるようにする。

   - 収録している4回の調査のどれかが無い、または1回分の行数が
     48地域 × 4曜日 × 3男女 × 23行動 = 13,248 でない
   - (年, 地域, 曜日, 男女, 行動の種類) の重複
   - 指標・標本数・推定人口・地域名・名称のどれかが NULL
   - 20区分の総平均時間の和が1日 (1,440分) と合わない。20個の値の丸めで最大10分ずれうる (実測は4分)
   - 1次・2次・3次活動が内訳の和と合わない。最大10区分と再掲自身の丸めで5.5分まで (実測は3分)
   - 土曜日・日曜日の総平均時間が 行動者平均時間 × 行動者率 と合わない。3つの指標の取り違えで落ちる。
     丸めの幅は、総平均時間0.5分 + 行動者平均時間の丸め0.5分 × 率 + 率の丸め0.05ポイント × 時間。
     平日と週全体は曜日ごとの値の平均で、この式が成り立たないので見ない
   - 週全体の総平均時間が (平日 × 5 + 土曜日 + 日曜日) ÷ 7 と1分を超えてずれる。平日・週全体の取り違えで落ちる
   - 曜日・男女・行動の種類・地域の名称で元の統計表と結合して、総平均時間が一致しない。stg はコードで対応を
     付けるので、同じ区分の中の入れ替わり (介護・看護と育児、土曜日と日曜日など) はこの検査で落ちる。
     名称の差は、括弧の全角と半角、2016年と2021年の「01_」などの接頭辞、2006年の「学習・研究」だけをそろえる
   - 標本数と推定人口の男女の和が総数と合わない。推定人口は千人の丸めで2まで許す
   - 全国の家事の総平均時間が女より男で長い。男女の取り違えで落ちる #}
WITH t AS (
    SELECT * FROM {{ ref('time_use_average_time_by_activity_and_prefecture') }}
),

years AS (
    SELECT 'rows_per_year' AS check_name, y.year::VARCHAR AS key, count(t.year)::DOUBLE AS difference
    FROM (VALUES (2006), (2011), (2016), (2021)) AS y(year)
    LEFT JOIN t ON y.year = t.year
    GROUP BY y.year
    HAVING count(t.year) <> 48 * 4 * 3 * 23
),

duplicated AS (
    SELECT 'duplicated', concat_ws('/', year, area_code, day_type_code, sex_code, activity_code), count(*)::DOUBLE
    FROM t
    GROUP BY year, area_code, day_type_code, sex_code, activity_code
    HAVING count(*) > 1
),

missing AS (
    SELECT 'missing', concat_ws('/', year, area_code, day_type_code, sex_code, activity_code), NULL::DOUBLE
    FROM t
    WHERE average_minutes IS NULL OR participant_average_minutes IS NULL OR participation_rate IS NULL
        OR sample_size IS NULL OR population_thousands IS NULL
        OR area_name IS NULL OR day_type IS NULL OR sex IS NULL
),

day_total AS (
    SELECT 'day_total', concat_ws('/', year, area_code, day_type_code, sex_code),
        sum(average_minutes) FILTER (WHERE NOT is_subtotal) - 1440 AS difference
    FROM t
    GROUP BY year, area_code, day_type_code, sex_code
    HAVING difference IS NULL OR abs(difference) > 10
),

subtotals AS (
    SELECT 'subtotal', concat_ws('/', year, area_code, day_type_code, sex_code, activity_category),
        sum(average_minutes) FILTER (WHERE NOT is_subtotal)
            - max(average_minutes) FILTER (WHERE is_subtotal) AS difference
    FROM t
    GROUP BY year, area_code, day_type_code, sex_code, activity_category
    HAVING difference IS NULL OR abs(difference) > 5.5
),

metrics AS (
    SELECT 'metrics', concat_ws('/', year, area_code, day_type_code, sex_code, activity_code),
        average_minutes - participant_average_minutes * participation_rate / 100 AS difference
    FROM t
    WHERE day_type_code IN ('3', '4')
        AND abs(difference) > 0.51 + 0.005 * participation_rate + 0.0005 * participant_average_minutes
),

week AS (
    SELECT 'week', concat_ws('/', year, area_code, sex_code, activity_code),
        max(average_minutes) FILTER (WHERE day_type_code = '1')
            - (5 * max(average_minutes) FILTER (WHERE day_type_code = '2')
                + max(average_minutes) FILTER (WHERE day_type_code = '3')
                + max(average_minutes) FILTER (WHERE day_type_code = '4')) / 7 AS difference
    FROM t
    GROUP BY year, area_code, sex_code, activity_code
    HAVING difference IS NULL OR abs(difference) > 1
),

by_sex AS (
    SELECT 'by_sex', concat_ws('/', year, area_code, day_type_code),
        greatest(
            abs(sum(CASE sex_code WHEN '0' THEN sample_size ELSE -sample_size END)) * 1000,
            abs(sum(CASE sex_code WHEN '0' THEN population_thousands ELSE -population_thousands END))
        )::DOUBLE AS difference
    FROM t
    WHERE activity_code = '01'
    GROUP BY year, area_code, day_type_code
    HAVING difference IS NULL OR difference > 2
),

sexes AS (
    SELECT 'sexes', concat_ws('/', year, day_type_code),
        (max(average_minutes) FILTER (WHERE sex_code = '1')
            - max(average_minutes) FILTER (WHERE sex_code = '2'))::DOUBLE AS difference
    FROM t
    WHERE area_code = '00000' AND activity_code = '07'
    GROUP BY year, day_type_code
    HAVING difference IS NULL OR difference >= 0
),

source_names AS (
    {% set clean = "regexp_replace(translate(%s, '()', '（）'), '^[0-9R]+_(（再掲）)?', '')" %}
    {% for y, model, day, sex, activity, area, where in [
        (2006, 'raw_time_use_2006', 'cat02', 'cat01', 'cat03', 'area', "tab = '006'"),
        (2011, 'raw_time_use_2011', 'cat01', 'cat02', 'cat03', 'area', "cat03 BETWEEN '007' AND '029'"),
        (2016, 'raw_time_use_average_2016', 'cat01', 'cat04', 'cat05', 'cat02', "cat03 = '0' AND cat05 NOT IN ('H01', 'H02')"),
        (2021, 'raw_time_use_average_2021', 'cat01', 'cat03', 'cat04', 'area', "cat02 = '99000'")
    ] %}
    SELECT
        {{ y }} AS year,
        {{ clean | replace('%s', area ~ "_metadata->>'$.name'") }} AS area_name,
        {{ clean | replace('%s', day ~ "_metadata->>'$.name'") }} AS day_type,
        {{ clean | replace('%s', sex ~ "_metadata->>'$.name'") }} AS sex,
        CASE {{ clean | replace('%s', activity ~ "_metadata->>'$.name'") }}
            WHEN '学習・研究（学業以外）' THEN '学習・自己啓発・訓練（学業以外）'
            ELSE regexp_replace({{ clean | replace('%s', activity ~ "_metadata->>'$.name'") }}, '^総平均時間（(.*)）$', '\1')
        END AS activity,
        value
    FROM {{ ref(model) }}
    WHERE {{ where }}
    {% if not loop.last %}UNION ALL{% endif %}
    {% endfor %}
),

names AS (
    SELECT 'names', concat_ws('/', year, area_name, day_type, sex, activity), t.average_minutes - n.value AS difference
    FROM t
    FULL JOIN source_names AS n USING (year, area_name, day_type, sex, activity)
    WHERE t.average_minutes IS DISTINCT FROM n.value
)

SELECT * FROM years
UNION ALL SELECT * FROM duplicated
UNION ALL SELECT * FROM missing
UNION ALL SELECT * FROM day_total
UNION ALL SELECT * FROM subtotals
UNION ALL SELECT * FROM metrics
UNION ALL SELECT * FROM week
UNION ALL SELECT * FROM by_sex
UNION ALL SELECT * FROM sexes
UNION ALL SELECT * FROM names

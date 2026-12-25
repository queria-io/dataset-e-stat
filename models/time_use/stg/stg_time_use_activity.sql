{# 社会生活基本調査 調査票Ａの生活時間（10歳以上）を、調査年ごとの表から1つに積む。
   1行 = 調査年 × 地域 × 曜日 × 男女 × 行動の種類。3つの指標と標本数・推定人口を列に並べる。

   年で違うのは軸の持ち方で、そろえるときの読み方は次のとおり。
   - 2006年: 指標が表章項目（006 総平均時間・007 行動者平均時間・009 行動者率）。標本数と推定人口は別の表
   - 2011年: 指標と行動の種類が1つの軸（007〜029 総平均時間・030〜052 行動者平均時間・
     053〜075 行動者率。001 標本数・002 推定人口）
   - 2016年: 指標ごとに表が分かれ、地域は2桁の都道府県番号。行動の種類の軸に H01 サンプルサイズ・
     H02 推定人口が混ざる
   - 2021年: 指標ごとに表が分かれ、サンプルサイズと推定人口は別の表

   行動の種類は2016年・2021年の符号（01〜20・R1〜R3）にそろえる。2006年と2011年の
   コードは並び順の番号なので、名称は年の並びではなくこの対応表で付ける。
   曜日は 2006年・2011年の 001/002/009/016 を 1〜4 に、男女は 001/002/003 を 0〜2 に直す。

   取得は tables.yml の api_params で地域と人口集中地区の区分を絞っている。merge で積むので絞る前に
   取った行が raw に残りうるため、ここの絞り込みは外さない。 #}
{% set activities = [
    ('01', '睡眠', 'primary'), ('02', '身の回りの用事', 'primary'), ('03', '食事', 'primary'),
    ('04', '通勤・通学', 'secondary'), ('05', '仕事', 'secondary'), ('06', '学業', 'secondary'),
    ('07', '家事', 'secondary'), ('08', '介護・看護', 'secondary'), ('09', '育児', 'secondary'),
    ('10', '買い物', 'secondary'), ('11', '移動（通勤・通学を除く）', 'tertiary'),
    ('12', 'テレビ・ラジオ・新聞・雑誌', 'tertiary'), ('13', '休養・くつろぎ', 'tertiary'),
    ('14', '学習・自己啓発・訓練（学業以外）', 'tertiary'), ('15', '趣味・娯楽', 'tertiary'),
    ('16', 'スポーツ', 'tertiary'), ('17', 'ボランティア活動・社会参加活動', 'tertiary'),
    ('18', '交際・付き合い', 'tertiary'), ('19', '受診・療養', 'tertiary'), ('20', 'その他', 'tertiary'),
    ('R1', '１次活動', 'primary'), ('R2', '２次活動', 'secondary'), ('R3', '３次活動', 'tertiary')
] %}
WITH activities AS (
    -- code_2006 は 002〜021 と 023・025・026、position は 2011年の軸で指標ごとの先頭からの順番
    SELECT * FROM (VALUES
        {% for code, name, category in activities %}
        ('{{ code }}', '{{ name }}', '{{ category }}', {{ loop.index0 }},
            '{{ {'R1': '023', 'R2': '025', 'R3': '026'}.get(code) or '%03d' % (loop.index + 1) }}'){{ "," if not loop.last }}
        {% endfor %}
    ) AS t(activity_code, activity, activity_category, position, code_2006)
),

y2006 AS (
    SELECT
        r.time, r.area, r.cat02 AS day, r.cat01 AS sex, a.activity_code,
        MAX(r.value) FILTER (WHERE r.tab = '006') AS average_minutes,
        MAX(r.value) FILTER (WHERE r.tab = '007') AS participant_average_minutes,
        MAX(r.value) FILTER (WHERE r.tab = '009') AS participation_rate
    FROM {{ ref('raw_time_use_2006') }} AS r
    INNER JOIN activities AS a ON r.cat03 = a.code_2006
    GROUP BY ALL
),

y2011 AS (
    SELECT
        r.time, r.area, r.cat01 AS day, r.cat02 AS sex, a.activity_code,
        MAX(r.value) FILTER (WHERE r.metric = 0) AS average_minutes,
        MAX(r.value) FILTER (WHERE r.metric = 1) AS participant_average_minutes,
        MAX(r.value) FILTER (WHERE r.metric = 2) AS participation_rate
    FROM (
        SELECT *, (cat03::INTEGER - 7) // 23 AS metric, (cat03::INTEGER - 7) % 23 AS position
        FROM {{ ref('raw_time_use_2011') }}
        WHERE cat03 BETWEEN '007' AND '075'
    ) AS r
    INNER JOIN activities AS a USING (position)
    GROUP BY ALL
),

y2016 AS (
    SELECT time, cat02 || '000' AS area, cat01 AS day, cat04 AS sex, right(cat05, 2) AS activity_code,
        MAX(value) FILTER (WHERE metric = 'average') AS average_minutes,
        MAX(value) FILTER (WHERE metric = 'participant_average') AS participant_average_minutes,
        MAX(value) FILTER (WHERE metric = 'participation_rate') AS participation_rate
    FROM (
        {% for m in ['average', 'participant_average', 'participation_rate'] %}
        SELECT '{{ m }}' AS metric, time, cat01, cat02, cat03, cat04, cat05, value
        FROM {{ ref('raw_time_use_' ~ m ~ '_2016') }}
        {% if not loop.last %}UNION ALL{% endif %}
        {% endfor %}
    )
    WHERE cat03 = '0' AND length(cat05) = 5
    GROUP BY ALL
),

y2021 AS (
    SELECT time, area, cat01 AS day, cat03 AS sex, cat04 AS activity_code,
        MAX(value) FILTER (WHERE metric = 'average') AS average_minutes,
        MAX(value) FILTER (WHERE metric = 'participant_average') AS participant_average_minutes,
        MAX(value) FILTER (WHERE metric = 'participation_rate') AS participation_rate
    FROM (
        {% for m in ['average', 'participant_average', 'participation_rate'] %}
        SELECT '{{ m }}' AS metric, time, area, cat01, cat02, cat03, cat04, value
        FROM {{ ref('raw_time_use_' ~ m ~ '_2021') }}
        {% if not loop.last %}UNION ALL{% endif %}
        {% endfor %}
    )
    WHERE cat02 = '99000'
    GROUP BY ALL
),

-- 標本数（人）と推定人口（千人）。行動の種類によらず、年・地域・曜日・男女ごとに1つ
counts AS (
    SELECT s.time, s.area, s.cat02 AS day, s.cat01 AS sex,
        s.value AS sample_size, p.value AS population_thousands
    FROM {{ ref('raw_time_use_sample_2006') }} AS s
    INNER JOIN {{ ref('raw_time_use_population_2006') }} AS p USING (time, area, cat01, cat02)
    UNION ALL
    SELECT time, area, cat01, cat02,
        MAX(value) FILTER (WHERE cat03 = '001'), MAX(value) FILTER (WHERE cat03 = '002')
    FROM {{ ref('raw_time_use_2011') }}
    WHERE cat03 IN ('001', '002')
    GROUP BY ALL
    UNION ALL
    SELECT time, cat02 || '000', cat01, cat04,
        MAX(value) FILTER (WHERE cat05 = 'H01'), MAX(value) FILTER (WHERE cat05 = 'H02')
    FROM {{ ref('raw_time_use_average_2016') }}
    WHERE cat03 = '0' AND cat05 IN ('H01', 'H02')
    GROUP BY ALL
    UNION ALL
    SELECT time, area, cat01, cat03,
        MAX(value) FILTER (WHERE tab = '202126A99B99'), MAX(value) FILTER (WHERE tab = '202101A02')
    FROM {{ ref('raw_time_use_population_2021') }}
    WHERE cat02 = '99000'
    GROUP BY ALL
),

stacked AS (
    SELECT * FROM y2006
    UNION ALL SELECT * FROM y2011
    UNION ALL SELECT * FROM y2016
    UNION ALL SELECT * FROM y2021
),

areas AS (
    SELECT DISTINCT area, area_metadata->>'$.name' AS area_name
    FROM {{ ref('raw_time_use_average_2021') }}
)

SELECT
    CAST(left(s.time, 4) AS INTEGER) AS year,
    s.area,
    n.area_name,
    CASE WHEN s.area = '00000' THEN 'national' ELSE 'prefecture' END AS area_kind,
    CASE WHEN s.area <> '00000' THEN left(s.area, 2) END AS prefecture_code,
    CASE s.day WHEN '001' THEN '1' WHEN '002' THEN '2' WHEN '009' THEN '3' WHEN '016' THEN '4' ELSE s.day END AS day_type_code,
    CASE s.sex WHEN '001' THEN '0' WHEN '002' THEN '1' WHEN '003' THEN '2' ELSE s.sex END AS sex_code,
    s.activity_code,
    a.activity,
    a.activity_category,
    left(s.activity_code, 1) = 'R' AS is_subtotal,
    s.average_minutes,
    s.participant_average_minutes,
    s.participation_rate,
    c.sample_size,
    c.population_thousands
FROM stacked AS s
INNER JOIN activities AS a USING (activity_code)
LEFT JOIN areas AS n ON s.area = n.area
LEFT JOIN counts AS c ON s.time = c.time AND s.area = c.area AND s.day = c.day AND s.sex = c.sex
WHERE right(s.area, 3) = '000'

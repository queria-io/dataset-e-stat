-- 令和2年国勢調査のGMLから、各図形の内点を選んだ。
WITH examples(key_code, duplicate_symbol, longitude, latitude) AS (
    VALUES
        ('042021700', 'E2', 141.56758835, 38.29123278), -- 石巻市鮎川浜の島
        ('092041080', 'E2', 139.60727476, 36.46359994), -- 佐野市仙波町の飛び地
        ('08207001707', 'E2', 139.88229223, 36.32237696), -- 茨城県結城市の栃木県側の飛び地
        ('042021700', 'E1', 141.51799289, 38.29702876), -- 鮎川浜の代表境界
        ('304270030', NULL, 135.96694208, 33.93916053) -- 和歌山県北山村の単一境界
),
matches AS (
    SELECT
        e.key_code,
        e.duplicate_symbol,
        COUNT(b.key_code) AS match_count,
        COUNT(*) FILTER (
            WHERE b.key_code = e.key_code
              AND b.duplicate_symbol IS NOT DISTINCT FROM e.duplicate_symbol
              AND b.prefecture_code = LEFT(e.key_code, 2)
              AND b.city_code = SUBSTRING(e.key_code, 3, 3)
        ) AS expected_count
    FROM examples AS e
    LEFT JOIN {{ ref('boundary_small_area_boundary_parts') }} AS b
        ON ST_Covers(b.geometry, ST_Point(e.longitude, e.latitude))
    GROUP BY e.key_code, e.duplicate_symbol
)
SELECT *
FROM matches
WHERE match_count <> 1 OR expected_count <> 1

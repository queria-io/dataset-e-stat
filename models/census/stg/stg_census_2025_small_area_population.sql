{# 令和7年国勢調査 小地域集計の第1-2表・第2表・第5-1表と、第3表の平均年齢を、地域で1行にまとめる。
   第1-2表は秘匿が無く、すべての地域に実数がある。ほかの表は秘匿の地域が NULL で、合算先の地域に含まれる #}
WITH population AS (
    SELECT
        {{ e_stat_census_2025_area_code() }} AS area,
        {{ e_stat_census_2025_area_name() }} AS area_name,
        {{ e_stat_census_2025_value('人口_総数') }} AS population,
        {{ e_stat_census_2025_value('人口_男') }} AS population_male,
        {{ e_stat_census_2025_value('人口_女') }} AS population_female,
        {{ e_stat_census_2025_value('世帯数') }} AS households
    FROM {{ ref('raw_census_2025_small_area_population') }}
),

nationality AS (
    SELECT
        {{ e_stat_census_2025_area_code() }} AS area,
        {{ e_stat_census_2025_cat02('人口_総数') }} AS cat02,
        市区町村コード || NULLIF(秘匿先情報, '') AS merged_into_area,
        {{ e_stat_census_2025_value('日本人人口_総数') }} AS population_japanese,
        {{ e_stat_census_2025_value('日本人人口_男') }} AS population_japanese_male,
        {{ e_stat_census_2025_value('日本人人口_女') }} AS population_japanese_female,
        {{ e_stat_census_2025_value('外国人人口_総数') }} AS population_foreign,
        {{ e_stat_census_2025_value('外国人人口_男') }} AS population_foreign_male,
        {{ e_stat_census_2025_value('外国人人口_女') }} AS population_foreign_female
    FROM {{ ref('raw_census_2025_small_area_nationality') }}
),

household AS (
    SELECT
        {{ e_stat_census_2025_area_code() }} AS area,
        {{ e_stat_census_2025_value('世帯数_一般世帯') }} AS households_general,
        {{ e_stat_census_2025_value('世帯数_施設等の世帯') }} AS households_institutional,
        {{ e_stat_census_2025_value('世帯人員_一般世帯') }} AS household_members_general,
        {{ e_stat_census_2025_value('世帯人員_施設等の世帯') }} AS household_members_institutional
    FROM {{ ref('raw_census_2025_small_area_household_type') }}
),

age AS (
    SELECT
        {{ e_stat_census_2025_area_code() }} AS area,
        {{ e_stat_census_2025_average('平均年齢') }} AS average_age
    FROM {{ ref('raw_census_2025_small_area_age') }}
    WHERE 男女 = '総数'
)

SELECT *
FROM population
LEFT JOIN nationality USING (area)
LEFT JOIN household USING (area)
LEFT JOIN age USING (area)
ORDER BY area

{# 令和2年国勢調査 小地域(町丁・字等)の職業(大分類)別就業者数。area_code は境界データ small_area の key_code と同一体系。
   職業の見出しは「総数」と「Ａ管理的職業従事者」の形で、先頭の1文字が大分類の記号。 #}
SELECT
    area_code,
    concat(city_name, area_name) AS area_name,
    CASE item WHEN '総数' THEN '0' ELSE translate(substr(item, 1, 1), 'ＡＢＣＤＥＦＧＨＩＪＫＬ', 'ABCDEFGHIJKL') END AS occupation_code,
    CASE item WHEN '総数' THEN item ELSE substr(item, 2) END AS occupation,
    secrecy_code,
    CASE secrecy_code WHEN '0' THEN '無し' WHEN '1' THEN '合算' WHEN '2' THEN '秘匿' END AS secrecy,
    CASE WHEN merged_into IS NOT NULL THEN substr(area_code, 1, 5) || merged_into END AS merged_into_area_code,
    {{ cell_number('value') }} AS employed_persons,
    source_url
FROM {{ ref('raw_census_small_area_occupation') }}

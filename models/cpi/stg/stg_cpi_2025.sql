{# tab_name を残す理由と並び順の理由は stg_cpi と同じ。

   単位は tab_metadata から取る。取得に使う estat_api_dlt_helper は、ページの最初の行に
   ある列だけを読むので、単位の無い指数の行から始まるページでは、続く変化率の行の unit が落ちる。 #}
SELECT
    tab,
    tab_metadata->>'$.name' AS tab_name,
    cat01,
    cat01_metadata->>'$.name' AS item_name,
    area,
    area_metadata->>'$.name' AS area_name,
    time,
    time_metadata->>'$.name' AS time_name,
    TRY_CAST(regexp_extract(time_metadata->>'$.name', '(\d{4})', 1) AS INTEGER) AS year,
    tab_metadata->>'$.unit' AS unit,
    TRY_CAST(value AS DOUBLE) AS value
FROM {{ ref('raw_cpi_2025') }}
ORDER BY tab, area, time, cat01

{{ config(pre_hook="{{ accommodation_coverage_guard() }}") }}

SELECT *
FROM {{ ref('stg_accommodation_prefecture_monthly') }}
ORDER BY month, prefecture_code

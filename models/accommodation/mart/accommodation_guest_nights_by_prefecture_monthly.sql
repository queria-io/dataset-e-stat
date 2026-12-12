SELECT *
FROM {{ ref('stg_accommodation_prefecture_monthly') }}
ORDER BY month, prefecture_code

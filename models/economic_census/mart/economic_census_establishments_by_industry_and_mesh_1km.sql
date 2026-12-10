{# 平成28年経済センサス‐活動調査 1kmメッシュ別の産業大分類別 事業所数・従業者数 (縦持ち)。
   事業所の所在地で数えるので、従業地ベースの分布になる。 #}
SELECT * RENAME (cat01 AS item_code) FROM {{ ref('stg_mesh_establishment') }}

# 消費者物価指数（price_indexes_by_item）

消費者物価指数（2020年基準）です。品目別の価格指数を全国・地域・都市階級別に月次／年次で収録します。テーブルは `e_stat.cpi.price_indexes_by_item`。

出典: [総務省統計局 消費者物価指数（2020年基準）](https://www.e-stat.go.jp/stat-search/database?statdisp_id=0003427113)

2025年を100とする指数は [`price_indexes_by_item_2025_base`](cpi_price_indexes_by_item_2025_base.md) にあります。

## 列の使い方

年次データだけを取りたいときは `time_name LIKE '____年'`、月次は `time_name LIKE '%月'` で絞り込みます。

## 全国・総合指数の年次推移

```sql
SELECT year, value
FROM e_stat.cpi.price_indexes_by_item
WHERE tab = '1' AND item_code = '0001' AND area_name = '全国'
  AND time_name LIKE '____年'
ORDER BY year
```

## 品目を探す

```sql
SELECT DISTINCT item_code, item_name
FROM e_stat.cpi.price_indexes_by_item
WHERE item_name LIKE '%米%'
ORDER BY item_code
LIMIT 20
```

## 特定品目の月次推移（直近）

米類（`0004`）の直近12か月の指数を取り出します。

```sql
SELECT time_name, value
FROM e_stat.cpi.price_indexes_by_item
WHERE tab = '1' AND item_code = '0004' AND area_name = '全国'
  AND time_name LIKE '%月'
ORDER BY time DESC
LIMIT 12
```

## 補足: cpi.price_indexes_by_item

品目別価格指数を全国・地域・都市階級別の月次／年次で収録。
指数は地域ごとに 2020年 = 100 に揃えてあるため、地域間で水準を比べても意味を持たない。
比較できるのは同じ地域の時間変化か、tab=2/3 の変化率。
表章（tab）は「指数」「前月比・前年比・前年度比」「前年同月比」の3種類を含む。
品目（item_code）は総合・10大費目から個別品目までの790区分。
地域（area_code）は全国・都市階級・地方・都道府県庁所在市など67区分。

# 消費者物価指数 2025年基準（price_indexes_by_item_2025_base）

消費者物価指数（2025年基準）です。品目別の価格指数と変化率を、全国・地域・都市階級・都市別に月次・年次・年度で収録します。テーブルは `e_stat.cpi.price_indexes_by_item_2025_base`。

出典: [総務省統計局 消費者物価指数（2025年基準）](https://www.e-stat.go.jp/stat-search/database?statdisp_id=0004052037)

## 列の使い方

- 表章（`tab`）は `1`=指数、`2`=前月比・前年比・前年度比、`3`=前年同月比です。
- 月次は `time_name LIKE '%月'`、年次は `time_name LIKE '____年'`、年度は `time_name LIKE '%年度'` で絞り込みます。
- 最新の月と年は東京都区部（`13100`）の値だけのことがあります。最新の値を選ぶときは、先に地域を絞ります。

## 全国・総合の指数と前年同月比（直近12か月）

```sql
SELECT
    time_name,
    max(value) FILTER (WHERE tab = '1') AS price_index,
    max(value) FILTER (WHERE tab = '3') AS year_on_year_percent
FROM e_stat.cpi.price_indexes_by_item_2025_base
WHERE item_code = '0001' AND area_code = '00000' AND time_name LIKE '%月'
GROUP BY time, time_name
ORDER BY time DESC
LIMIT 12
```

## 都市別の前年同月比（生鮮食品を除く総合）

市の `area_code` は標準地域コードなので、`soumu.code.municipalities` などと結合できます。東京都区部の `13100` は特別区をまとめた1行です。

```sql
SELECT area_code, area_name, value
FROM e_stat.cpi.price_indexes_by_item_2025_base
WHERE tab = '3' AND item_code = '0161' AND time_name = '2026年11月'
  AND area_code >= '01000'
ORDER BY value DESC
```

## 過去の指数と変化率

2025年より前の指数は、過去の基準の指数を 2025年 = 100 に換算した接続指数です。変化率は接続指数から計算し直さず、各基準で公表された値をそのまま使っています。2025年の変化率も、前年比・前年度比・前年同月比・1月の前月比などは2020年基準の値です（[統計局の説明](https://www.stat.go.jp/data/cpi/2025/sokyu.html)）。このため、2025年までの変化率は、この表の指数から計算した値と一致しないことがあります。

## 2020年基準の表との違い

2020年基準の指数は [`price_indexes_by_item`](cpi_price_indexes_by_item.md) にあります。2つの表の指数は基準の年が違うので、つなげて比べられません。

- 品目: 塩さば・グミ・プロテインパウダーなどが加わり、ネクタイ・ビデオソフトレンタル料・振込手数料などがなくなりました。`item_code` が同じでも名前が変わった品目があります（`1952` はノンアルコールビールから炭酸飲料Ｃ）。加わった品目の指数は2025年からです。
- 地域: 2020年基準の市の `area_code` は `01A01`（札幌市）の形で、2025年基準は標準地域コードの `01100` です。`area_name` はどちらも「01100 札幌市」です。

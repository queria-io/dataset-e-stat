# 普通貿易統計 品目別・国別の輸出入（月次）

| テーブル | 内容 | 主なカラム |
|---------|------|-----------|
| exports_imports_by_commodity_and_country_monthly | 輸出入・年・月・統計品目番号（9桁）・国ごとの数量と金額（1988年〜） | flow / year / month / hs_code / hs2 / hs4 / hs6 / country_code / country_name / unit1 / unit2 / quantity1 / quantity2 / value_thousand_yen / release |
| source_files | 取得したファイルの一覧。1 行が 1 つのファイル | source_url / page_url / sha256 / bytes / retrieved_at |

財務省の普通貿易統計のうち、品別国別表（全国分）です。輸出と輸入それぞれについて、統計品目番号
（9桁）と国の組ごとに、月の数量と金額を持ちます。1988年から最新の公表月まで、約5,000万行あります。
数量も金額も0の月は行にしていません。

## 統計品目番号

`hs_code` は輸出入統計品目表の統計品目番号（9桁）で、先頭6桁が国際的な HS コードです。
`hs2`（類）・`hs4`（項）・`hs6`（号）で上位の分類に集計できます。輸出と輸入で品目表が別なので、
同じ番号でも中身が違うことがあります。品目は年によって新設・統合されます。
「03XXXXXXA」のように X を含む番号は、原典が個別の品目を出さずにまとめた行です。

品目名はこのテーブルにありません。税関の輸出統計品目表・輸入統計品目表で引いてください。

## 数量と金額

金額 `value_thousand_yen` の単位は千円です。輸出は FOB、輸入は CIF の価格です。
数量は第1数量・第2数量の2つがあり、単位は `unit1`・`unit2` に入っています（KG・NO=個数 など）。
品目ごとに単位が違うので、品目をまたいで数量を足さないでください。

```sql
-- 2024年 国別の輸出額の上位（兆円）
SELECT country_name, round(sum(value_thousand_yen) / 1e9, 1) AS export_trillion_yen
FROM e_stat.trade.exports_imports_by_commodity_and_country_monthly
WHERE flow = 'export' AND year = 2024
GROUP BY country_name
ORDER BY export_trillion_yen DESC
LIMIT 5;
```

品目で絞る問い合わせは、`hs_code` の範囲（`hs_code LIKE '8703%'` など）で絞ると読む量が少なくなります。
行は統計品目番号の順に並べて書いてあり、1つの行グループに近い番号の行がまとまっています。

## 新しい年の値

2024年までは確定値を一度取り込んだもので、2025年からは毎日の更新で e-Stat から取り直して置き換えます。新しい年の値は確報・速報で、後から直ることがあります。`release` に、その行を取った
ファイルの公表の段階（確定・確々報・確報・輸入9桁速報 など）が入っています。

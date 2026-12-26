# 全国家計構造調査 住居の所有関係別の資産・負債

| テーブル | 内容 | 主な列 |
|---------|------|-----------|
| assets_by_type_and_tenure | 現住居の所有関係（持ち家・民営借家・公営借家など）別の、1世帯当たりの資産・負債の額。全国の総世帯・二人以上の世帯・単身世帯。2024年 | household_type_code / tenure_code / asset_type_code / households / amount_per_household_yen |

2024年全国家計構造調査 所得資産集計の統計表 0004056055（第4-17表）のうち、全世帯・住宅ローン残高の平均の行です。

```sql
-- 住居の所有関係別の、1世帯当たり貯蓄現在高と負債現在高（万円）
SELECT tenure,
    round(max(amount_per_household_yen) FILTER (WHERE asset_type_code = '21') / 10000) AS savings,
    round(max(amount_per_household_yen) FILTER (WHERE asset_type_code = '22') / 10000) AS liabilities
FROM e_stat.household_structure.assets_by_type_and_tenure
WHERE household_type_code = '0'
GROUP BY tenure_code, tenure
ORDER BY tenure_code;
```

## 使うときの注意

- 所有関係の 0 平均、2 借家（21〜24 の合計）、資産・負債の種類の大分類と内訳が同じ列に並びます。足すときは同じ段の行に絞ります
- 世帯数分布（households）は加重平均のウエイトで、世帯の数を推計したものではありません
- 額が NULL の行は、該当する世帯が標本に無いか、額が公表されていない行です。二人以上の世帯の寮・寄宿舎は標本がありません
- 標本調査なので、都市再生機構・公社等借家や寮・寄宿舎のように標本の少ない行はぶれが大きくなります

出典: 総務省統計局 2024年（令和6年）全国家計構造調査。
https://www.e-stat.go.jp/dbview?sid=0004056055

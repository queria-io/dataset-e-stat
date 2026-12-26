# 全国家計構造調査 貯蓄現在高階級別の世帯

| テーブル | 内容 | 主な列 |
|---------|------|-----------|
| households_by_savings_class_and_prefecture | 貯蓄現在高階級（平均と19区分）別の世帯数分布と、1世帯当たりの貯蓄・負債・資産・年間収入。全国と都道府県、総世帯・二人以上の世帯・単身世帯。2024年 | area_code / household_type_code / savings_class_code / savings_lower / savings_upper / households / savings_per_household_yen |

2024年全国家計構造調査 所得資産集計の統計表 0004068049（第6-105表）のうち、全世帯・世帯主の性別平均で、全国と都道府県の行です。

```sql
-- 都道府県別の、貯蓄現在高2000万円以上の世帯の割合
SELECT area_name,
    round(100.0 * sum(households) FILTER (WHERE savings_lower >= 2000) / sum(households), 1) AS share_pct
FROM e_stat.household_structure.households_by_savings_class_and_prefecture
WHERE area_level = 'prefecture' AND household_type_code = '0' AND savings_class_code <> '00'
GROUP BY area_name
ORDER BY share_pct DESC;
```

## 世帯数分布の使い方

世帯数分布（households）は、階級の値を加重平均するためのウエイトです。原典は「当該世帯属性の世帯数を推計したものではない」と注記しているので、
世帯の数としてではなく、割合を計算するときに使ってください。01〜19 の和は平均（00）の行と、丸めの範囲（最大4世帯）で一致します。
平均（00）と19区分、総世帯（0）と二人以上（1）・単身（2）が同じ列にあるので、足すときはどちらかに絞ります。

標本調査なので、都道府県の単身世帯のように標本の少ない行はぶれが大きくなります。標本の無い階級は households が NULL、
標本の少ない階級は1世帯当たりの額が NULL です。集計に使った標本の世帯数（sample_households）は平均（00）の行だけにあります。

出典: 総務省統計局 2024年（令和6年）全国家計構造調査。
https://www.e-stat.go.jp/dbview?sid=0004068049

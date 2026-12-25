# 住宅・土地統計調査 最寄りの医療機関までの距離別主世帯数

| テーブル | 内容 | 主な列 |
|---------|------|-----------|
| households_by_household_type_and_medical_distance | 主世帯数を世帯の型（34区分）・最寄りの医療機関までの距離（4区分）で分けた表。全国・都道府県・21大都市。2023年 | area_code / area_name / area_level / parent_area / household_type_code / household_type / distance_code / distance / households |

令和5年住宅・土地統計調査の統計表 0004025594（第207-1表）です。地域は全国・都道府県・21大都市（政令指定都市と東京都特別区部）だけで、ほかの市区町村は載りません。標本調査の推定値です。

```sql
-- 最寄りの医療機関まで 500m 以上の主世帯の割合が高い都道府県
SELECT area_code, area_name,
    round(100.0 * sum(households) FILTER (WHERE distance_code IN ('3', '4'))
        / sum(households) FILTER (WHERE distance_code IN ('1', '2', '3', '4')), 1) AS beyond_500m_pct
FROM e_stat.housing_survey.households_by_household_type_and_medical_distance
WHERE household_type_code = '0' AND area_level = 'prefecture'
GROUP BY area_code, area_name
ORDER BY beyond_500m_pct DESC
LIMIT 10;
```

## 距離の測り方

距離は、調査区の中心から最寄りの医療機関までの、道路に沿った最短の距離です。住宅ごとの距離ではありません。

## 計と内訳が同じ列に並ぶ

世帯の型は、総数（0）、世帯人員（1〜6）、その内訳（11 65歳未満の単身、12 65歳以上の単身、211 高齢夫婦など）が同じ列にあります。距離も総数（0）と内訳（1〜4）が同じ列にあります。集計するときは使わない軸を総数（0）に固定します。固定しないと二重に数えます。

## 標本調査の誤差

住宅・土地統計調査は標本調査で、小さい地域や小さい区分ほど推定値の誤差が大きくなります。

出典: 総務省統計局 令和5年住宅・土地統計調査。
https://www.e-stat.go.jp/stat-search/database?statdisp_id=0004025594

# 学校保健統計調査（height_and_weight_by_age_and_prefecture_annual）

5〜17歳の身長・体重・座高の平均値と標準偏差を、都道府県別・年齢別・男女別に収録します。

- `e_stat.school_health.height_and_weight_by_age_and_prefecture_annual`: 37,440行

収録は1996〜2025年度です。年齢は各年度4月1日現在の満年齢です。

出典: [文部科学省 学校保健統計調査](https://www.e-stat.go.jp/stat-search/files?toukei=00400002)

## 17歳の身長の推移

```sql
SELECT year, sex, height_mean
FROM e_stat.school_health.height_and_weight_by_age_and_prefecture_annual
WHERE area_code = '00000' AND age = 17
ORDER BY sex_code, year
```

17歳の全国平均は30年度を通じて男子170.6〜170.9cm、女子157.8〜158.1cmに収まります。

## 標本調査であること

在学者から抜いた標本の集計です。2006〜2025年度の表の注では、1県あたりの調査対象者は1つの年齢・男女で186〜1,284人です。都道府県の平均値の年度差や県どうしの差は標準偏差（身長で4〜9cm）に比べて小さいことが多く、標本の誤差の内側にある差を順位として読まないでください。

## 測定時期が違う年度

健康診断は例年4月1日〜6月30日に行いますが、2020〜2023年度は新型コロナウイルス感染症の影響で年度末まで延長されました。成長の早い時期に測定時期がずれるので、ほかの年度と単純に比較できません。11歳男子の全国の体重は2019年度38.7kg、2020年度40.4kg、2021年度39.6kgです。

## 欠けている値

座高は2015年度を最後に調査項目から外れたので、2016年度以降は NULL です。2011年度の岩手県・宮城県・福島県は東日本大震災の影響で調査していないため、すべての値が NULL です。

## 丸め

1999・2000・2011年度の原典ファイルには表示より細かい桁を持つセルがあり、公表の桁（平均値は小数1位、標準偏差は小数2位）に四捨五入しています。

## 補足: 学校保健統計調査 都道府県別の身長・体重（school_health スキーマ）

| テーブル | 内容 | 主なカラム |
|---------|------|-----------|
| height_and_weight_by_age_and_prefecture_annual | 身長・体重・座高の平均値と標準偏差。都道府県別・年齢（5〜17歳）別・男女別。1996〜2025年度 | year / age / sex_code / area_code / area_name / prefecture_code / height_mean / height_standard_deviation / weight_mean / weight_standard_deviation / sitting_height_mean / sitting_height_standard_deviation |

文部科学省の学校保健統計調査のうち、都道府県表の「都道府県別 身長・体重の平均値及び標準偏差」です。
年度・年齢・男女・地域（全国と47都道府県）ごとに1行で、37,440行です。年齢は各年度4月1日現在の満年齢です。

## 補足: school_health.height_and_weight_by_age_and_prefecture_annual

年齢は5〜17歳（各年度4月1日現在の満年齢）、地域は全国と47都道府県。
収録は1996年度〜2025年度の30年度、37,440行。
2025年度の全国の17歳の身長は男 170.6cm・女 157.9cm（1996年度 170.9cm・158.1cm）。
2020〜2023年度は新型コロナウイルス感染症の影響で、例年4〜6月に行う健康診断を年度末まで延長して実施した。

# 小売物価統計調査 調査品目の年平均価格（average_prices_by_item_and_city_annual）

同じ品物が市によっていくらで売られているかを、指数ではなく円のまま収録します。テーブルは `e_stat.retail_price.average_prices_by_item_and_city_annual`。2000年から2025年までの1,207,312行です。

出典: [総務省統計局 小売物価統計調査（動向編） 調査品目の年平均価格](https://www.e-stat.go.jp/stat-search/database?statdisp_id=0003420453)

## 列の使い方

地域は都道府県庁所在市及び人口15万以上の市で、1年に載るのは71〜81市です。47都道府県すべてに1市以上ありますが、全国計の行はありません。

## 品目を探す

```sql
SELECT DISTINCT cat02, item_name
FROM e_stat.retail_price.average_prices_by_item_and_city_annual
WHERE item_name LIKE '%コーヒー%'
ORDER BY cat02
```

## 同じ品目の市別価格

食パン（`01021`）の2024年の価格を高い順に並べます。2024年は那覇市の718円が最も高く、函館市の304円が最も安い値です。

```sql
SELECT area_name, value
FROM e_stat.retail_price.average_prices_by_item_and_city_annual
WHERE cat02 = '01021' AND year = 2024 AND value IS NOT NULL
ORDER BY value DESC
```

## ある市の価格の推移

```sql
SELECT year, value
FROM e_stat.retail_price.average_prices_by_item_and_city_annual
WHERE cat02 = '01021' AND area_code = '13100'
ORDER BY year
```

## 都道府県を付けて見る

`area_code` は5桁の標準地域コードそのものなので、`soumu.code.municipalities` と直接つなげます。

```sql
SELECT m.prefecture, p.area_name, p.value
FROM e_stat.retail_price.average_prices_by_item_and_city_annual p
JOIN soumu.code.municipalities m ON m.area_code = p.area_code
WHERE p.cat02 = '01021' AND p.year = 2024 AND p.value IS NOT NULL
ORDER BY p.value DESC
```

## 品目をまたいで価格を比べない

価格は品目ごとに決められた数量（1kg当たり・100g当たりなど）に対する額ですが、その数量はこの表に入っていません。`value` を品目間で並べても意味を持ちません。比べられるのは同じ品目の市どうしか、同じ品目・同じ市の年どうしです。数量の規格は[統計局の調査品目及び基本銘柄](https://www.stat.go.jp/data/kouri/doukou/3.html#meigara)にあります。

## 単位が円でない品目がある

`unit` は全行「円」ですが、火災・地震保険料の5品目（`03182`〜`03184`, `03186`, `03187`）は保険料率で、実際の単位は割合です。見分けられるのは `item_note` の【表章単位：割合】だけです。`value` が 0 の行（公立高校授業料や保育料の無償化）と、負の行（電気代の燃料費調整単価）もあります。

## その年に調査していない組合せは NULL

市と品目の組合せの22%は `value` が NULL です。調査を終えた品目も掲載を終えた市も行としては残るので、その年に実際に値がある組合せだけが必要なら `value IS NOT NULL` で絞ります。

## 市のコードは政令指定都市への移行で変わる

`soumu.code.municipalities` とつながるのは95コード中88件です。つながらない7件は政令指定都市になる前のコードで、`area_note` に有効期間が入ります。

```
浦和市 11204（〜2001年4月） → さいたま市 11244（2001年5月〜2003年3月） → さいたま市 11100
新潟市 15201（〜2007年3月） → 新潟市 15100
```

市の時系列を通して見るときは、コードではなく市の名称で寄せるか `code.municipality_changes` で対応させます。

## cpi.price_indexes_by_item との違い

`cpi.price_indexes_by_item` は地域ごとに2020年 = 100 に揃えた指数なので、市どうしの水準は比べられません。比べられるのは同じ地域の時間変化です。円の水準で市を並べられるのはこの表です。地域コードの体系も違い、`cpi.price_indexes_by_item` は `01A01` 形式、`household.expenditure_by_item` は `01003` 形式で、どちらも `area_name` の先頭5桁がこの表の `area_code` にあたります。

全国統一価格品目（たばこ・郵便料金など）は市別に調査しないのでこの表にはありません。

## 補足: 小売物価統計調査 調査品目の年平均価格（retail_price スキーマ）

| テーブル | 内容 | 主なカラム |
|---------|------|-----------|
| average_prices_by_item_and_city_annual | 都道府県庁所在市及び人口15万以上の市の品目別年平均価格 | cat02 / item_name / item_note / area_code / area_name / year / unit / value |

地域は延べ95コードで、1年に載るのは71〜81市です。47都道府県すべてに1市以上ありますが、
全国計の行はありません。品目は延べ872銘柄で、1年に載るのは534〜693です。市と品目の
組合せの22%は `value` が NULL で、その年その市で調査していないことを表します。

#### 単位が円でない品目がある

`unit` は全行「円」ですが、火災・地震保険料の5品目（3182〜3184, 3186, 3187）は保険料率で、
実際の単位は割合です。見分けられるのは `item_note` の【表章単位：割合】だけです。3186・3187
は2024年までが円、2025年から割合なので、同じ品目コードで単位が切り替わります。

#### 調査を終えた品目と市が同じ列に残る

品目名と市名の末尾には【2021年12月調査終了】【2015年01月から3511 電気代】のような注記が
付きます。`item_note` / `area_note` がその注記で、注記の無い行は NULL です。現役の品目だけを
見るときは調査終了の注記を除きます。

## 補足: retail_price.average_prices_by_item_and_city_annual

品目ごとの小売価格を「円」そのもので市別に収録する。
cpi.price_indexes_by_item が地域ごとに2020年=100 に揃えた指数で水準を比べられないのに対して、こちらは同じ年の市どうしを金額のまま比べられる。
収録は2000年〜2025年の26年、1,207,312行。
品目ごとの数量規格（1kg当たり・100g当たりなど）はこの表に入っていないので、品目をまたいで価格を比べることはできない。
全国統一価格品目（たばこ・郵便料金など）は市別の調査をしないのでこの表に無く、別の統計表に載る。

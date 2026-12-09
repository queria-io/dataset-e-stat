# 家計調査 品目別の支出金額・購入数量

| テーブル | 内容 | 主なカラム |
|---------|------|-----------|
| expenditure_by_item | 二人以上の世帯の品目別支出金額。全国と県庁所在市等53地域の月次・年次 | item_code / item_name / item_level / item_parent / cat02 / area_code / frequency / year / month / unit / value |
| purchase_quantity_by_item | 二人以上の世帯の品目別購入数量。月次は全国のみ、年次は53地域 | 同上 |
| expenditure_by_item_and_age | 二人以上の世帯の品目別支出金額を世帯主の年齢階級別に。全国の年次 | item_code / item_name / cat02 / age_class_code / age_lower / age_upper / year / unit / value |

家計調査 家計収支編 二人以上の世帯の品目分類（2025年改定）です。2025年改定の統計表は
1985年1月まで遡って組み替えられているので、旧改定（平成17／22／27年・2020年）の表は
取り込んでいません。

統計表全体では月次が1985年1月〜2026年6月、年次が1985年〜2025年ですが、収録期間は
世帯区分と地域で違います（後述）。

cpi.price_indexes_by_item と突き合わせると、値上がりと支出・数量の動きを並べられます。ただし
地域コードの体系が違います。札幌市は household が `01003`、cpi が `01A01` で、`area_code` で
結合すると全国（`00000`）しか当たりません。市の名称（`area_name`）はどちらも
「01100 札幌市」の形で一致するので、そちらで結合します。

## 月次と年次

月次と年次を1つの表に積んであります。時間軸コードが衝突しない（月次は 2024000101、
年次は 2024000000）ので、`frequency` で絞ります。絞らずに合計すると二重に数えます。

年次は年平均ではなく12か月の合計（年間額・年間量）です。ただし単位が円でない項目
（世帯人員・世帯主の年齢・持家率など）だけは年平均で、合計にはなりません。

## 品目の階層

総額・費目・品目が同じ列に縦に並びます。深さは item_level、親は item_parent に出ています。

item_level = 1 は22項目あって、消費支出・10大費目に加えて財・サービス支出計や
消費支出(基礎・選択)といった別集計、さらに世帯人員のような世帯属性まで同居しています。
level = 1 を足し上げても消費支出にはなりません。消費支出（001100000）と一致するのは
10大費目（010000000〜100000000）の合計です。

```sql
-- 食料の内訳（2024年・全国・二人以上の世帯）
SELECT item_name, value
FROM e_stat.household.expenditure_by_item
WHERE item_parent = '010000000'
  AND cat02 = '03' AND area_code = '00000' AND frequency = '年次' AND year = 2024
ORDER BY value DESC;
```

## 世帯区分

cat02 に4区分あります。01・02 は農林漁家世帯を除くベース、03・04 はそれを含むベースです。
区分名の括弧内は「（1985年～2007年,2017年）」となっていますが、実データは 01・02 が
1985〜2017年の連続、03・04 が2000年〜で、**2000〜2017年の18年は両方に行があります**。
絞らずに集計するとその18年を二重に数えます。

地域別の内訳を持つのは 03（二人以上の世帯）だけです。04（うち勤労者世帯）には
全国の行しかありません。

## 地域

全国と、47県庁所在市に川崎市・相模原市・浜松市・堺市・北九州市を加えた52市の53区分です。
都道府県別はありません。東京は「13100 東京都区部」で、特別区をまとめた1行です。
area_name の先頭に付く5桁が標準地域コードで、area_code 自体（01003 など）とは別体系です。

市の行が始まる時期は全国より遅く、月次は2007年9月からです。1985〜1999年の月次は
cat02 = 01・02（農林漁家世帯を除く）の全国行にしかありません。

## 数量と単価

purchase_quantity_by_item は数量を調査している204品目だけです。単位は品目ごとに違う（米は1kg、パンは1g、
電気代は1kWh）ので、品目をまたいで足せません。月次は全国だけで、県庁所在市別は年次のみです。

品目コードは expenditure_by_item と共通なので、両表を結合すると単価が出ます。

```sql
-- 全国の米の1kg当たり支出額（2024年・月次）
SELECT e.time_name, e.value AS yen, q.value AS kg, e.value / q.value AS yen_per_kg
FROM e_stat.household.expenditure_by_item e
JOIN e_stat.household.purchase_quantity_by_item q
  ON e.item_code = q.item_code AND e.cat02 = q.cat02 AND e.area_code = q.area_code AND e.time = q.time
WHERE e.item_code = '010110001' AND e.cat02 = '03' AND e.area_code = '00000'
  AND e.frequency = '月次' AND e.year = 2024
ORDER BY e.month;
```

## 世帯主の年齢階級別

expenditure_by_item_and_age は世帯主の年齢階級ごとの1世帯当たりの年間支出額です。全国の年次だけで、
2000年からあります。品目コードは expenditure_by_item と同じです。

年齢階級は3通りの刻みが重なって並びます。10歳刻み（29歳以下・30～39歳〜60～69歳・70歳以上）、
5歳ずらした10歳刻み（25～34歳〜55～64歳）、65歳以上です。age_class_code で1つの刻みに絞ってから
比べます。

```sql
-- 補習教育の年齢階級別の年間支出額（2024年・二人以上の世帯）
SELECT age_class, value
FROM e_stat.household.expenditure_by_item_and_age
WHERE item_code = '080300000' AND cat02 = '03' AND year = 2024
  AND age_class_code IN ('430', '303', '304', '305', '306', '570')
ORDER BY age_class_code;
```

出典: 総務省統計局 家計調査 家計収支編 二人以上の世帯 品目分類（2025年改定）。
https://www.stat.go.jp/data/kakei/

## 補足: household.expenditure_by_item

1世帯当たりの金額で、月次は1か月の額、年次は12か月の合計（年間額）。
ただし世帯人員・世帯主の年齢・持家率など単位が円でない項目だけは年次が年平均になる。
月次と年次を1つの表に積んであるので、frequency で絞らないと粒度が混ざる。
cat02=01/02（農林漁家世帯を除く）は全国だけの1985年〜2017年、cat02=03/04 は2000年〜で、県庁所在市の月次は2007年9月から。
地域（area_code）は全国と47県庁所在市に川崎・相模原・浜松・堺・北九州を加えた53区分で、都道府県別ではない。

## 補足: household.purchase_quantity_by_item

1世帯当たりの数量で、月次は1か月分、年次は12か月の合計（年間量）。
月次は全国（area_code=00000）だけで、県庁所在市別があるのは年次のみ。
統計表全体では月次が1985年1月〜2026年6月、年次が1985年〜2025年だが、収録期間は世帯区分と品目で違う（cat02=01/02 は2017年まで、03/04 は2000年〜）。
数量を調査している204品目だけで、支出金額（expenditure_by_item）より少ない。
品目コードはexpenditure と同じ体系なので、単価は両表を item_code で結合して求める。

## 補足: household.expenditure_by_item_and_age

1世帯当たりの年間の支出金額（12か月の合計）を、世帯主の年齢階級別に持つ。全国の年次だけ。
年齢階級は10歳刻み・5歳ずらした10歳刻み・65歳以上が重なるので、age_class_code で1つの刻みに絞る。

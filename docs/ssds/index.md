# 社会・人口統計体系（SSDS）

社会・人口統計体系（SSDS）の指標を、11分野（A〜K）× 都道府県・市区町村の22テーブルに収録しています。都道府県のテーブルは `e_stat.social_demographic_statistics.<分野>_by_prefecture_annual`、市区町村のテーブルは `e_stat.social_demographic_statistics.<分野>_by_city_annual` です。分野ごとの代表的な指標と SQL の例は、各分野の都道府県のテーブル（例: [A 人口・世帯](../../models/social_demographic_statistics/mart/pref/social_demographic_statistics_population_and_households_by_prefecture_annual.fdl.md)）の使い方ガイドにあります。

出典: [社会・人口統計体系（SSDS）](https://www.e-stat.go.jp/statistics/00200502)

## SSDS 共通のカラム構成

social_demographic_statistics スキーマの22テーブルはすべて同じ9カラムです。指標を `item_code`（分類事項コード）で絞り込み、`area_name`（地域）と `year`（年）で必要な行を取り出すのが基本です。

- item_code: 分類事項の項目符号（例: `A1101` = 総人口）
- item_name: 分類事項名（例: `A1101_総人口`）
- item_parent_code: 上位項目の符号（5桁の項目は NULL）
- area_code: 地域コード（全国は `00000`、都道府県は `13000` のような5桁）
- area_name: 地域名（`全国` / `東京都` など）
- time_name: 時間軸名（例: `2020年度`）
- year: 年
- unit: 単位（例: `人`）
- value: 統計値

`unit` は指標ごとに違います（`人` / `世帯` / `千円` / `％` など）。`item_code` を絞らずに `value` を合計しても意味を持ちません。

## 行の粒度

social_demographic_statistics の22テーブルは `item_code` × `area_code` × `time_name` で一意です。同じ指標・同じ地域・同じ時点の行は1行しかないので、`SUM` や `JOIN` の前に重複を取り除く必要はありません。

2026年7月まで、同一条件で値の等しい行が最大3行返ることがありました。現在は解消しています。`MAX(value)` や `DISTINCT` で重複を除いている既存のクエリは、1行に対する演算になるだけなのでそのままでも正しく動きます。

なお `area_name` には集計行が含まれます。都道府県テーブルには `全国`、市区町村テーブルには政令指定都市の市全体（例: `愛知県 名古屋市`）と `東京都 特別区部` が入っており、個別の地域と一緒に `SUM` すると二重計上になります。

```sql
-- 全国の集計行を除いて都道府県だけを合計する
SELECT year, SUM(value) AS population
FROM e_stat.social_demographic_statistics.population_and_households_by_prefecture_annual
WHERE item_code = 'A1101' AND area_name <> '全国'
GROUP BY year
ORDER BY year
```

市区町村テーブルは政令指定都市の合計行（`01100` 札幌市）と行政区（`01101` 中央区）が同居します。市区町村単位で数えるときは `soumu.code.municipalities` の `is_municipality` で絞ります。

```sql
-- 政令市を1団体として数え、行政区は数えない
SELECT m.prefecture, COUNT(*) AS municipalities
FROM e_stat.social_demographic_statistics.population_and_households_by_city_annual p
JOIN soumu.code.municipalities m ON p.area_code = m.area_code
WHERE p.item_code = 'A1101' AND p.year = 2020 AND m.is_municipality
GROUP BY m.prefecture
ORDER BY municipalities DESC
LIMIT 5
```

## 項目符号の構造

項目符号は[総務省の定義](https://www.stat.go.jp/data/ssds/2.html)で桁数が決まっています。分野1文字 + 大分類1桁 + 小分類1桁 + 項目2桁 の5桁が項目で、その下に副区分が付いたものが7桁以上です。副区分は1階層だけなので、5桁を超えるコードの親は先頭5桁になります。

```
A1101      総人口          （項目 = 5桁）
A110101    総人口（男）    （副区分。親は A1101）
```

項目と副区分は同じ列に並ぶので、`LIKE 'J1104%'` で絞ると両方返ってきます。`item_parent_code` で切り分けます。

```sql
-- 項目だけ
SELECT DISTINCT item_code, item_name
FROM e_stat.social_demographic_statistics.welfare_and_social_security_by_prefecture_annual
WHERE item_parent_code IS NULL
```

```sql
-- 生活保護扶助世帯数（J1104）の副区分だけ
SELECT DISTINCT item_code, item_name
FROM e_stat.social_demographic_statistics.welfare_and_social_security_by_prefecture_annual
WHERE item_parent_code = 'J1104'
```

ただし副区分が親を分割しているとは限りません。系統によって性質が違います。

| 系統 | 親 | 副区分の合計 | 副区分の性質 |
|------|---:|----------:|-----------|
| A1101 総人口 | 14,047,594 | 14,047,594 | 男女で分割されている |
| J1102 生活保護被保護実世帯数 | 230,706 | 200,729 | 「うち母子世帯」などの部分集合 |

（東京都・2020年度）

副区分を合計して親の代わりにするのは、その系統が分割になっていることを確かめてからにしてください。親の値がある指標は、親をそのまま使うのが安全です。

親自身がデータを持たないこともあります。定義に「大分類、小分類等の分類項目名（データはない）も併せて記載しています」とあるとおりで、`A1601`（未婚人口）のように副区分だけが公開されている系統があります。

## 指標を探す: items

どの `item_code` を使えばよいかは `items` を `item_name` で検索して調べます。`item_code` はそのまま各カテゴリテーブルの `item_code` の値です。`#` で始まる item_code は算出指標の定義で、各カテゴリテーブルには収録されていないため除外します。

```sql
SELECT DISTINCT table_title, item_code, item_name, unit
FROM e_stat.social_demographic_statistics.items
WHERE item_name LIKE '%総人口%'
  AND item_code NOT LIKE '#%'
ORDER BY item_code
LIMIT 20
```

## 基本パターン1: 全国の時系列

`area_name = '全国'` で絞るだけです。`item_code` × `area_code` × `year` で1行なので、集約は要りません。

```sql
SELECT year, value AS population
FROM e_stat.social_demographic_statistics.population_and_households_by_prefecture_annual
WHERE item_code = 'A1101' AND area_name = '全国'
ORDER BY year
```

## 基本パターン2: 都道府県ランキング（最新年）

最新年をサブクエリで求め、`全国` を除いて並べます。この形はどのカテゴリでも使えます。

```sql
SELECT area_name, value AS population
FROM e_stat.social_demographic_statistics.population_and_households_by_prefecture_annual
WHERE item_code = 'A1101'
  AND area_name <> '全国'
  AND year = (SELECT MAX(year) FROM e_stat.social_demographic_statistics.population_and_households_by_prefecture_annual WHERE item_code = 'A1101')
ORDER BY population DESC
LIMIT 10
```

指標によって収録の終わる年が違うため、最新年は `item_code` ごとに求めます。テーブル全体の `MAX(year)` を使うと、その年に値のない指標が空になります。

市区町村単位で見たい場合は `population_and_households_by_city_annual` 以下の `*_municipal_*` テーブルを使います。`area_name` は `茨城県 つくば市` のように県名と市区町村名が入ります。

## 分野一覧（SSDS）

| 分野 | 都道府県テーブル | 市区町村テーブル |
|------|----------------|----------------|
| A 人口・世帯 | population_and_households_by_prefecture_annual | population_and_households_by_city_annual |
| B 自然環境 | natural_environment_by_prefecture_annual | natural_environment_by_city_annual |
| C 経済基盤 | economic_base_by_prefecture_annual | economic_base_by_city_annual |
| D 行政基盤 | administrative_base_by_prefecture_annual | administrative_base_by_city_annual |
| E 教育 | education_by_prefecture_annual | education_by_city_annual |
| F 労働 | labor_by_prefecture_annual | labor_by_city_annual |
| G 文化・スポーツ | culture_and_sports_by_prefecture_annual | culture_and_sports_by_city_annual |
| H 居住 | housing_by_prefecture_annual | housing_by_city_annual |
| I 健康・医療 | health_and_medical_care_by_prefecture_annual | health_and_medical_care_by_city_annual |
| J 福祉・社会保障 | welfare_and_social_security_by_prefecture_annual | welfare_and_social_security_by_city_annual |
| K 安全 | safety_by_prefecture_annual | safety_by_city_annual |

## 補足: データ出典

[e-Stat（政府統計の総合窓口）](https://www.e-stat.go.jp/)の API から取得した「社会・人口統計体系」のデータです。
都道府県別・市区町村別に、以下の11カテゴリの統計指標を収録しています。

## 補足: テーブル構造

全テーブル共通のカラム構成です。

- item_code: 分類事項の項目符号（例: 「J1102」）
- item_name: 分類事項名（例: 「J1102_現に保護を受けた生活保護被保護実世帯数」）
- item_parent_code: 上位項目の符号（5桁の項目は NULL）
- area_code / area_name: 地域コード / 地域名
- time_name: 時間軸名（例: 「2020年度」）
- year: time_name から抽出した西暦4桁
- unit: 単位（例: 「人」「km2」）
- value: 統計値

項目と副区分が同じ列に混在するので、`item_parent_code` で切り分けます。

副区分が親を分割しているとは限りません。A1101 のように男女で分割される系統もあれば、
J1102 のように「うち」項目だけが並んでいて親に届かない系統もあります。
親自身がデータを持たないこともあります（分類項目名だけが定義され、副区分のみ
公開されている系統が 621 件）。

地域も同様に、都道府県版は全国計（area_code = 00000）を、市区町村版は政令指定都市の
合計行と行政区をどちらも含みます。市区町村単位で数えるときは
`soumu.code.municipalities` の `is_municipality` で絞ります。

## 補足: 指標別の収録年（social_demographic_statistics.series_coverages）

収録年は指標ごとに違います。毎年更新される系列と、国勢調査ベースで5年ごとの系列が
同じテーブルに混在するため、テーブル全体の `MAX(year)` は「どこまで新しいか」の
答えになりません。`population_and_households_by_prefecture_annual` はテーブルとしては 2025 年まで入っていますが、
2025 年に届く指標は 594 のうち 12 だけで、307 は 2020 年で止まります。

`social_demographic_statistics.series_coverages` が指標ごとの収録年を持っています。22テーブル分をまとめた
約 5,000 行の表で、22テーブルを走査せずに引けます。

```sql
SELECT table_name, item_code, item_name, min_year, max_year, year_count
FROM e_stat.social_demographic_statistics.series_coverages
WHERE table_name = 'economic_base_by_city_annual'
  AND item_code IN ('C120110', 'C120120')
```

`year_count` が `max_year - min_year + 1` に満たなければ、その系列は年が飛んでいます。

収録年は地域をまたいだ和です。`max_year` は「どこかの地域で」その年まで入っていることを
表すので、地域を1つに絞って使うときは、その地域にその年の行があるかを別に確かめます
（`economic_base_by_city_annual` では199指標中114指標で最新年が地域ごとに違います）。

## 補足: social_demographic_statistics.items

社会・人口統計体系（SSDS）の基礎データ項目一覧。
都道府県・市区町村の全22表で利用可能な統計指標とその分類体系を提供する。

## 補足: social_demographic_statistics.series_coverages

社会・人口統計体系（SSDS）22表の指標（item_code）ごとに、値が入っている最も古い年と最も新しい年、 および年数を収録する。
指標を指定してこの表を引くと、実データを走査せずに収録年が分かる。

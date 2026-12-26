# 統計表カタログと指標定義

どんな統計表・指標が収録されているかを調べるためのメタデータです。

- `e_stat.catalog.statistics_tables`: 統計表のカタログ（政府統計名・分野・集計地域区分などで横断検索）
- `e_stat.catalog.release_schedule`: 各府省の統計の公表予定（公表日・時刻・府省）
- `e_stat.social_demographic_statistics.items`: 社会・人口統計体系の指標定義（`item_code` が各カテゴリテーブルの `item_code`）
- `e_stat.social_demographic_statistics.series_coverages`: 指標ごとの収録年（`item_code` 単位の `min_year` / `max_year`）

## 統計表を探す: statistics_tables

```sql
SELECT stat_name, table_title, gov_org_name, collect_area, cycle
FROM e_stat.catalog.statistics_tables
WHERE table_title LIKE '%人口%'
LIMIT 20
```

主なカラム: `stats_data_id`（統計表ID）, `stat_name`（政府統計名）, `gov_org_name`（作成機関）, `table_title`（統計表題名）, `main_category` / `sub_category`（統計分野）, `collect_area`（集計地域区分）, `cycle`（周期）。

## 次の公表日を調べる: release_schedule

e-Stat の[公表予定一覧](https://www.e-stat.go.jp/release-calendar)を毎日取得した表です。

```sql
SELECT release_date, release_time, stat_name, release_title, source_url
FROM e_stat.catalog.release_schedule
WHERE stat_code = '00200573' AND release_date >= current_date
ORDER BY release_date, release_time;
```

「2027年1月下旬」のように日が決まっていない予定は、`release_date` が NULL です。`release_from` と `release_to` の範囲で絞ると、日が決まっていない予定も含めて探せます。

```sql
SELECT release_date_text, organization_name, stat_name, release_title
FROM e_stat.catalog.release_schedule
WHERE release_from <= DATE '2027-01-31' AND release_to >= DATE '2027-01-01'
ORDER BY release_from, release_time;
```

日程が変わった予定は、新しい日の行に置き換わります。

## 指標コードを探す: items

SSDS の各カテゴリテーブルで使う `item_code` は、ここで `item_name` を検索して特定します。各カテゴリテーブルの `item_code` には、ここの `item_code` の値をそのまま使います。`#` で始まる item_code は算出指標の定義で、各カテゴリテーブルには収録されていないため除外します。

```sql
SELECT DISTINCT table_title, item_code, item_name, unit
FROM e_stat.social_demographic_statistics.items
WHERE item_name LIKE '%就業者%'
  AND item_code NOT LIKE '#%'
ORDER BY item_code
LIMIT 20
```

## 分野ごとの指標数

```sql
SELECT table_title, COUNT(DISTINCT item_code) AS item_count
FROM e_stat.social_demographic_statistics.items
WHERE item_code NOT LIKE '#%'
GROUP BY table_title
ORDER BY item_count DESC
```

## 指標がいつからいつまで入っているか: series_coverages

収録年は指標ごとに違います。毎年更新される系列と、国勢調査ベースで5年ごとの系列が
同じテーブルに混在するため、テーブル全体の `MAX(year)` は「どこまで新しいか」の
答えになりません。`population_and_households_by_prefecture_annual` はテーブルとしては 2025 年まで入っていますが、
2025 年に届く指標は 594 のうち 12 だけで、307 は 2020 年で止まります。

`series_coverages` は 22 テーブル分の指標をまとめた約 5,000 行の表です。集計対象の
テーブルを走査せずに、指標を指定して収録年を引けます。

```sql
SELECT table_name, item_code, item_name, min_year, max_year, year_count
FROM e_stat.social_demographic_statistics.series_coverages
WHERE table_name = 'economic_base_by_city_annual'
  AND item_code IN ('C120110', 'C120120')
```

`year_count` は値が入っている年の数です。`max_year - min_year + 1` に満たなければ、
その系列は年が飛んでいます。

```sql
-- 5年ごとにしか入っていない指標を探す
SELECT table_name, item_code, item_name, min_year, max_year, year_count
FROM e_stat.social_demographic_statistics.series_coverages
WHERE table_name = 'population_and_households_by_prefecture_annual'
  AND year_count * 4 < max_year - min_year
ORDER BY item_code
```

`min_year` / `max_year` は値が入っている年で数えています。元データが「-」「X」で
`value` が NULL の行は含みません。

収録年は地域をまたいだ和です。`max_year` は「どこかの地域で」その年まで入っている
ことを表すので、地域を1つに絞って描くときは、その地域にその年の行があるかを
別に確かめてください（`economic_base_by_city_annual` では199指標中114指標で最新年が
地域ごとに違います）。

```sql
-- 指標と地域を決めてから、その地域の最新年を確かめる
SELECT max(year) AS max_year
FROM e_stat.social_demographic_statistics.economic_base_by_city_annual
WHERE item_code = 'C3107' AND area_code = '13101' AND value IS NOT NULL
```

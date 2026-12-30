# 国勢調査 小地域集計（census スキーマ）

町丁・字等の単位で、年齢・世帯・住宅・産業を集計したデータです。市区町村より細かい粒度で人の分布を見たいときに使います。境界データと結合すれば、そのまま地図に載せられます。

| テーブル | 内容 | 主分類（item_code） | value |
|---------|------|----------------|-------|
| population_by_age_and_small_area | 男女・年齢別人口 | 男女・年齢区分 | 人口 |
| population_by_age_and_small_area_2015 | 男女・年齢別人口（平成27年国勢調査） | 男女・年齢区分 | 人口 |
| households_by_family_type_and_small_area | 世帯の家族類型別一般世帯数 | 家族類型 | 一般世帯数 |
| employed_persons_by_industry_and_small_area | 産業大分類別就業者数 | 産業大分類 | 就業者数 |
| employed_persons_by_occupation_and_small_area | 職業大分類別就業者数 | 職業大分類（occupation_code） | 就業者数（employed_persons） |
| households_by_tenure_and_small_area | 住宅の所有関係別一般世帯数 | 住宅の種類・所有の関係 | 一般世帯数 |
| households_by_size_and_small_area | 世帯人員別一般世帯数 | 世帯人員 | 一般世帯数・一般世帯人員・1世帯当たり人員 |
| households_by_building_type_and_small_area | 住宅の建て方別世帯数 | 住宅の建て方 | 主世帯数 |
| households_by_economic_type_and_small_area | 世帯の経済構成別一般世帯数 | 世帯の経済構成 | 一般世帯数 |

令和2年と平成27年の8表とも `area_code` / `area_name` / `area_level` / `item_code` / 主分類名 / `cat02` / `secrecy` / `unit` / `value` の9カラムです。主分類の名称列だけテーブルごとに `age_class` / `family_type` / `industry` / `tenure` / `household_size` / `building_type` / `economic_type` と名前が違います。

`population_by_age_and_small_area_2015` は平成27年国勢調査の同じ表です。`area_code` は平成27年の町丁・字等のコードで、令和2年とは境界やコードが変わった地域で一致しません。

`households_by_size_and_small_area` は `item_code` によって単位が違います。`0010`〜`0060` は世帯数、`0070` は一般世帯人員（人）、`0080` は1世帯当たり人員（人／世帯）です。

出典: [統計GIS 小地域集計](https://www.e-stat.go.jp/gis)

## 令和7年国勢調査の表

令和7年（2025年）の表は、名前の末尾に `_2025` が付きます。産業と世帯の経済構成の表は、令和7年の小地域集計がまだ公表されていないため、令和2年だけです。

| テーブル | 内容 |
|---------|------|
| population_and_households_by_small_area_2025 | 人口・世帯数・日本人と外国人・平均年齢・世帯の種類（1地域1行） |
| population_by_age_and_small_area_2025 | 男女・年齢別人口 |
| households_by_family_type_and_small_area_2025 | 世帯の家族類型別一般世帯数 |
| households_by_size_and_small_area_2025 | 世帯人員別一般世帯数 |
| households_by_tenure_and_small_area_2025 | 住宅の所有関係別一般世帯数 |
| households_by_building_type_and_small_area_2025 | 住宅の建て方別世帯数 |

令和2年の表との違いは次のとおりです。

- 秘匿の地域の `value` は NULL です（令和2年の表は 0）。実数が合算の地域に含まれる点は同じです
- 令和2年の表に無い項目（75歳以上の5歳階級、単独世帯、給与住宅など）は `item_code` が NULL です。名称の列で選びます。年齢の表は `sex`・`age_from`・`age_to`・`age_level` でも選べます
- 人口と世帯数だけを使うときは `population_and_households_by_small_area_2025` を使ってください。`population`（男女別を含む）と `households` は秘匿が無く、すべての地域に実数があります

| area_level | 地域数 | 総人口 |
|-----------|-------:|-------:|
| municipality | 1,892 | 122,972,528 |
| small_area | 103,154 | 122,972,528 |
| small_area_detail | 149,268 | 79,698,146 |

```sql
-- 2020年から2025年の人口の増減を、町丁・字等の単位で（コードが同じ地域だけ）
SELECT n.area_code, n.area_name, o.value AS population_2020, n.population AS population_2025
FROM e_stat.census.population_and_households_by_small_area_2025 n
JOIN e_stat.census.population_by_age_and_small_area o USING (area_code)
WHERE o.item_code = '0010' AND o.secrecy = '無し' AND n.area_level = 'small_area' AND n.area_code LIKE '13101%'
ORDER BY n.population DESC
```

`area_code` は令和7年の区域のコードです。令和2年の区域を持つ `boundary.small_area_boundaries` と結合すると、総人口の 98.4% にあたる地域が一致します。区が再編された浜松市など、2020年の後にコードが変わった地域は一致しません。コードが同じでも、区域が変わっている地域があります。

出典: [令和7年国勢調査 小地域集計](https://www.e-stat.go.jp/stat-search/files?toukei=00200521&tstat=000001230925&tclass1=000001230926&tclass2=000001250569)

### 5年前の常住地と居住期間

市区町村・都道府県の単位で、住んでいる人が5年前にどこにいたかと、今の場所に住んでいる期間を持つ表が2つあります。

| テーブル | 行 | 内容 |
|---------|------|------|
| population_by_previous_residence_and_city_2025 | 地域 × 男女 × 年齢（5歳階級） | 5年前の常住地別の人口、転入者数、5年前の常住者の行き先、転出者数 |
| population_by_residence_duration_and_city_2025 | 地域 × 男女 × 居住期間 | 居住期間別の人口と、5年前の常住地の内訳 |

男女・年齢・居住期間の総数の行は無いので、`area_level` で粒度を1つに絞れば、そのまま合計できます。

```sql
-- 25〜39歳の国内の転入超過が多い市区町村
SELECT
    area_name,
    SUM(in_migrants - population_moved_from_abroad) AS in_migrants,
    SUM(out_migrants) AS out_migrants,
    SUM(in_migrants - population_moved_from_abroad - out_migrants) AS net_migration
FROM e_stat.census.population_by_previous_residence_and_city_2025
WHERE area_level IN ('city', 'town_village') AND age_from BETWEEN 25 AND 35
GROUP BY area_code, area_name
ORDER BY net_migration DESC
LIMIT 10
```

国外へ出た人は国内で調査されないので、`out_migrants` に入りません。`in_migrants` は国外からの人を含むので、差を取るときは上のように `population_moved_from_abroad` を引きます。

`in_migrants` と `out_migrants` が数える範囲は、`area_level` で変わります。都道府県の値は、市区町村の値の合計になりません。

| area_level | in_migrants | out_migrants |
|-----------|-------------|--------------|
| ward | 同じ市の他の区・県内他市町村・他県・国外から | 同じ市の他の区・県内他市町村・他県へ |
| city / town_village | 県内他市町村・他県・国外から | 県内他市町村・他県へ |
| prefecture | 他県・国外から | 他県へ |
| national | 国外から | NULL |

#### 不詳の扱い

2つの表は、不詳を補完していない原数値です。移動状況が不詳の人は全国で 1,504万人（12.2%）いて、東京都では 26.0%、岩手県では 3.4% です。移動した人の割合は、不詳を除いた人口で割って計算します。

```sql
-- 都道府県別の、5年間に移動した人の割合
SELECT
    area_name,
    ROUND(100.0 * (1 - SUM(population_same_address)
        / SUM(population - population_migration_status_unknown)), 1) AS pct_moved
FROM e_stat.census.population_by_previous_residence_and_city_2025
WHERE area_level = 'prefecture'
GROUP BY area_code, area_name
ORDER BY pct_moved DESC
```

総務省の結果の概要の値は、不詳を補完した別の集計（不詳補完値）です。全国の移動した人は、概要では 2,818万人、この表では 2,239万人です（移動前の市区町村が不詳の 6万人を除く）。

出典: [令和7年国勢調査 移動人口の男女・年齢等集計 第1表](https://www.e-stat.go.jp/dbview?sid=0004069856)、[第8-1表](https://www.e-stat.go.jp/dbview?sid=0004069850)、[結果の概要](https://www.stat.go.jp/data/kokusei/2025/kekka/pdf/outline_05.pdf)

以下は令和2年の表の説明です。

## 地域の粒度は3階層ある

`area_code` には市区町村・町丁・字等・その内訳が縦に並んでいます。粒度は `area_level` で判別します。

| area_level | 桁数 | 内容 | 地域数 | 総人口 |
|-----------|-----:|------|-------:|-------:|
| municipality | 5 | 市区町村 | 1,896 | 126,146,099 |
| small_area | 9 | 町丁・字等 | 102,874 | 126,146,099 |
| small_area_detail | 11 | 丁目など町丁・字等の内訳 | 148,268 | 80,726,789 |

`municipality` と `small_area` はどちらも全域を覆い、合計が一致します。`small_area_detail` は丁目に分かれている地域にしかないため全域を覆いません。

粒度を混ぜて集計すると二重・三重に数えることになります。

```sql
-- 町丁・字等の粒度で人口の多い順（全域を覆い、重複しない）
SELECT area_name, value AS population
FROM e_stat.census.population_by_age_and_small_area
WHERE item_code = '0010' AND area_level = 'small_area' AND area_code LIKE '13%'
ORDER BY population DESC
LIMIT 10
```

## 男女は item_code に入っている

`population_by_age_and_small_area` の `item_code` は男女と年齢区分をまとめて表します。総数が `0010`〜`0200`、男が `0210`〜`0400`、女が `0410`〜`0600` です。

各区分の中に「総数、年齢「不詳」含む」と5歳階級と4区分（15歳未満・15〜64歳・65歳以上・75歳以上）が同居しているので、`item_code` を絞らずに合計すると何重にも重複します。

```sql
-- 高齢化率（65歳以上 / 総数）を町丁・字等の単位で
SELECT
    t.area_name,
    t.value AS population,
    ROUND(100.0 * o.value / NULLIF(t.value, 0), 1) AS pct_65plus
FROM e_stat.census.population_by_age_and_small_area t
JOIN e_stat.census.population_by_age_and_small_area o
  ON t.area_code = o.area_code AND o.item_code = '0190'   -- 総数65歳以上
WHERE t.item_code = '0010'                       -- 総数、年齢「不詳」含む
  AND t.area_level = 'small_area'
  AND t.value >= 500
  AND t.area_code LIKE '08220%'                   -- つくば市
ORDER BY pct_65plus DESC
LIMIT 10
```

## 秘匿された行は 0 で入る

`cat02` は秘匿・合算区分です。1=無し、2=合算、3=秘匿。

秘匿（`cat02 = 3`）の行は `value` が 0 で入りますが「0人」ではなく非公表です。実数は合算（`cat02 = 2`）の地域に含まれています。そのまま合計すると実態より小さくなります。`population_by_age_and_small_area` では全行の 2.8% が秘匿です。

```sql
-- 秘匿を除いて数える（合算先には含まれているので総数は変わらない）
SELECT COUNT(*) FILTER (WHERE cat02 = '3') AS hidden, COUNT(*) AS total
FROM e_stat.census.population_by_age_and_small_area
WHERE item_code = '0010' AND area_level = 'small_area'
```

総人口だけを使うときは `boundary.small_area_boundaries` の `population` を使ってください。秘匿・合算の地域にも、その地域だけの人口が入っています。無しの地域では、どちらの表も同じ値です。

```sql
SELECT key_code, area_name, population
FROM e_stat.boundary.small_area_boundaries
WHERE city_and_county = '新宿区'
```

## 境界データと結合して地図にする

`area_code` は `boundary.small_area_boundaries` の `key_code` と同じ体系です。

ここが間違えやすいところで、**結合するときは `area_level` で絞らないでください。** `boundary.small_area_boundaries` は末端の区画だけを1行ずつ持っていて、丁目に分かれている地域は 11桁の行しかありません。`small_area`（9桁）に絞ってから結合すると、全国 1億2614万人のうち 4,530万人（36%）しか残りません。

`area_code = key_code` でそのまま結合すれば、末端の区画が自然に選ばれます。全国で 220,603 行・1億2603万人になります（境界の無い小地域が 30,539 件あるぶん 0.09% 足りません）。

```sql
-- 高齢化率を境界ポリゴン付きで取り出す（地図用）
SELECT
    b.area_name,
    ROUND(100.0 * o.value / NULLIF(t.value, 0), 1) AS pct_65plus,
    t.value AS population,
    ST_AsText(b.geometry) AS wkt
FROM e_stat.boundary.small_area_boundaries b
JOIN e_stat.census.population_by_age_and_small_area t ON t.area_code = b.key_code AND t.item_code = '0010'
JOIN e_stat.census.population_by_age_and_small_area o ON o.area_code = b.key_code AND o.item_code = '0190'
WHERE b.city_and_county = 'つくば市' AND t.value >= 500
ORDER BY pct_65plus DESC
LIMIT 20
```

市区町村の単位で足したいだけなら、境界を経由せず `area_level = 'municipality'` の行をそのまま使います。

## 市区町村コードで他のデータとつなぐ

`area_code` の先頭5桁が標準地域コードです。`soumu.code.municipalities` や SSDS の市区町村テーブルと突き合わせられます。

```sql
-- 小地域の人口を市区町村名付きで
SELECT m.prefecture, m.city_and_county, SUM(c.value) AS population
FROM e_stat.census.population_by_age_and_small_area c
JOIN soumu.code.municipalities m ON SUBSTR(c.area_code, 1, 5) = m.area_code
WHERE c.item_code = '0010' AND c.area_level = 'small_area'
GROUP BY m.prefecture, m.city_and_county
ORDER BY population DESC
LIMIT 10
```

## 補足: 国勢調査 小地域集計（census スキーマ）

令和2年国勢調査の町丁・字等別（小地域）集計です。area_code は同データセットの境界データ
`boundary.small_area_boundaries` の key_code と同一体系で、`key_code = area_code` で境界ポリゴンと結合できます。
area_code には市区町村・町丁・字等・その内訳の3階層が含まれ、粒度は `area_level` で判別
できます。桁数を揃えずに合計すると重複します。
分類は item_code（主分類）、cat02（秘匿・合算区分: 無し/合算/秘匿）です。

#### 地域の粒度

7表とも cat02 は秘匿・合算区分で、名称列は secrecy です。
population_by_age_and_small_area の男女は item_code 側（総数 / 男 / 女 × 年齢区分）に入っています。主分類の名称列はテーブルごとに
age_class / family_type / industry / tenure / household_size / building_type /
economic_type として展開しています。

出典: 総務省統計局 令和2年国勢調査 小地域集計（統計GIS）。https://www.e-stat.go.jp/gis

## 補足: census.population_by_age_and_small_area

令和2年国勢調査 小地域(町丁・字等)別 年齢(5歳階級・4区分)別、男女別人口。
area_code には市区町村(5桁)と小地域(9桁/11桁)の各階層が含まれる。
分類は item_code=男女・年齢区分（総数／男／女 × 5歳階級・4区分）、cat02=秘匿・合算区分(無し/合算/秘匿)。
男女は item_code 側に入っている。

## 補足: census.households_by_building_type_and_small_area

area_code には市区町村(5桁)と小地域(9桁/11桁)の各階層が含まれる。
分類は item_code=住宅の建て方(主世帯数・一戸建・長屋建・共同住宅とその階数区分・その他)、cat02=秘匿・合算区分(無し/合算/秘匿)。

## 補足: census.households_by_economic_type_and_small_area

area_code には市区町村(5桁)と小地域(9桁/11桁)の各階層が含まれる。
分類は item_code=世帯の経済構成(農林漁業就業者世帯・非農林漁業就業者世帯・非就業者世帯 など)、cat02=秘匿・合算区分(無し/合算/秘匿)。

## 補足: census.households_by_family_type_and_small_area

area_code には市区町村(5桁)と小地域(9桁/11桁)の各階層が含まれる。
分類は item_code=世帯の家族類型(一般世帯総数・親族世帯・核家族世帯・夫婦のみ・夫婦と子供 など)、cat02=秘匿・合算区分(無し/合算/秘匿)。

## 補足: census.households_by_size_and_small_area

area_code には市区町村(5桁)と小地域(9桁/11桁)の各階層が含まれる。
分類は item_code=世帯人員(一般世帯数・世帯人員1人〜5人・一般世帯人員・1世帯当たり人員)、cat02=秘匿・合算区分(無し/合算/秘匿)。

## 補足: census.households_by_tenure_and_small_area

area_code には市区町村(5桁)と小地域(9桁/11桁)の各階層が含まれる。
分類は item_code=住宅の種類・所有の関係(住宅に住む一般世帯・持ち家・民営借家 など)、cat02=秘匿・合算区分(無し/合算/秘匿)。

## 補足: census.employed_persons_by_industry_and_small_area

area_code には市区町村(5桁)と小地域(9桁/11桁)の各階層が含まれる。
分類は item_code=産業大分類(総数・農業林業・製造業・卸売小売業 など)、cat02=秘匿・合算区分(無し/合算/秘匿)。

## 働く場所・昼間人口と職業の市区町村別の表

年齢（5歳階級）まで分けた表が3つあります。どれも男女・年齢・区分の総数と内訳が同じ列に並ぶので、絞ってから合計します。

| テーブル | 地域 | 内容 |
|---------|------|------|
| daytime_population_by_age_and_city | 夜間人口は常住地、昼間人口は従業地・通学地 | 人口・就業者数・通学者数 |
| employed_persons_by_industry_and_workplace_city | 従業地 | 産業大分類別の就業者数 |
| employed_persons_by_occupation_and_city | 常住地 | 職業大分類別の就業者数 |

```sql
-- 市区町村別 20〜64歳の昼間人口
SELECT area_code, area_name, SUM(population) AS population
FROM e_stat.census.daytime_population_by_age_and_city
WHERE location_code = '1' AND sex_code = '0' AND age_class_code BETWEEN '03' AND '11'
  AND area_level IN ('city', 'town_village')
GROUP BY ALL;
```

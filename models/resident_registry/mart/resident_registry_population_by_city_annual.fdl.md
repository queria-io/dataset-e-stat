---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: resident_registry.population_by_city_annual
title:
  ja: 住民基本台帳 人口・世帯数・人口動態（市区町村別・年次）
  en: Basic Resident Register population, households, and vital events (by municipality,
    annual)
description:
  ja: '住民基本台帳に基づく人口・世帯数と1年間の出生・死亡・転入・転出を、全国・都道府県・市区町村ごとに1968年から年次で持つテーブルです。


    - 調査期日は2014年以降が1月1日、2013年以前が3月31日です

    - 住民区分（総計・日本人・外国人）と地域の粒度が同じ列に並ぶので、絞ってから合計してください'
  en: 'The population and number of households based on the Basic Resident Register,
    and the births, deaths, in-migration, and out-migration of a year, for the nation,
    prefectures, and municipalities, annually since 1968.


    - The survey date is January 1 from 2014 and March 31 through 2013.

    - Resident categories (total, Japanese, and foreign) and area granularities are
    in the same column, so filter before you sum.'
topics:
- e-stat
- 住民基本台帳
- 住基人口
- 人口
- 世帯数
- 人口動態
- 転入
- 転出
- 出生
- 死亡
- 市区町村
- 都道府県
- 外国人住民
sources:
- jinkou_jinkoudoutai-setaisuu
columns:
- name: reference_date
  title:
    ja: 調査期日（2014年以降は1月1日、2013年以前は3月31日）
    en: 'Survey reference date (from 2014: January 1; up to 2013: March 31)'
  description:
    ja: 人口・世帯数の調査期日。2014年以降は1月1日、2013年以前は3月31日。人口動態はこの日の直前1年間の値
    en: Reference date of the population and household count survey. January 1 from
      2014 onward, March 31 for 2013 and earlier. Vital statistics are values for
      the one year immediately before this date
- name: year
  title:
    ja: 年（reference_date の年）
    en: Year (year of reference_date)
  description:
    ja: reference_date の年。年次の時系列を並べるときの軸
    en: Year of reference_date. Axis for ordering annual time series
- name: resident_kind
  title:
    ja: 住民区分（total / japanese / foreign）
    en: Resident category (total / japanese / foreign)
  description:
    ja: 住民区分。total=総計、japanese=日本人住民、foreign=外国人住民。3区分が同じ列に縦に積まれるので、絞らずに合計すると二重に数える。3区分に分かれるのは2013年以降で、2012年以前は住民基本台帳が日本人住民のみを対象としていたため
      japanese だけになる
    en: Resident category. total=all residents, japanese=Japanese residents, foreign=foreign
      residents. The 3 categories are stacked in the same column, so summing without
      filtering counts twice. The split into 3 categories applies from 2013 onward;
      in 2012 and earlier, the Basic Resident Register covered only Japanese residents,
      so there is only japanese
- name: area_level
  title:
    ja: 地域の粒度（national / prefecture / municipality）
    en: Area granularity (national / prefecture / municipality)
  description:
    ja: 地域の粒度。national=全国計、prefecture=都道府県、municipality=市区町村。集計行と明細行が同じ表に同居するので、絞らずに合計すると重複する。municipality
      には郡・政令指定都市の合計・行政区も含まれる
    en: Area granularity. national=national total, prefecture=prefecture, municipality=municipality.
      Total rows and detail rows coexist in the same table, so summing without filtering
      double-counts. municipality also includes districts (gun), designated city totals,
      and administrative wards
- name: area_code
  title:
    ja: 標準地域コード（5桁）
    en: Standard area code (5 digits)
  description:
    ja: 標準地域コード（5桁）。local_government_code の先頭5桁で、census / boundary / soumu.code.municipalities
      と同じ体系。政令市とその区、郡とその町村を数え分けるには、このコードで soumu.code.municipalities を引いて area_kind
      / is_municipality を見る。全国計の行と、コードを持たない行では NULL
    en: Standard area code (5 digits). The first 5 digits of local_government_code;
      same system as census / boundary / soumu.code.municipalities. To count designated
      cities and their wards, or districts and their towns and villages, separately,
      look up soumu.code.municipalities with this code and check area_kind / is_municipality.
      NULL in the nationwide total rows and rows without a code
  entity: jp.city
- name: local_government_code
  title:
    ja: 全国地方公共団体コード（6桁）
    en: Local government code (6 digits)
  description:
    ja: 全国地方公共団体コード（6桁・チェックデジット付き）。元データの団体コードそのまま。全国計の行は NULL。東京都の島しょ集計行と2009年の北方領土6村もコードを持たず
      NULL になる
    en: Local government code (6 digits, with check digit). The organization code
      of the source data as is. NULL for nationwide total rows. The aggregate rows
      for the islands of Tokyo and the 6 villages of the Northern Territories in 2009
      also have no code and are NULL
  entity: jp.city
- name: prefecture
  title:
    ja: 都道府県名
    en: Prefecture name
  description:
    ja: 都道府県名。全国計の行では NULL
    en: Prefecture name. NULL for national total rows
- name: city_and_county
  title:
    ja: 市区町村名
    en: Municipality name
  description:
    ja: 市区町村名。元データの表記そのままで、郡に属する町村は「宮古郡多良間村」、政令市の区は「札幌市中央区」のように上位の名称が前に付く。全国計・都道府県の行では
      NULL
    en: Municipality name. As written in the source data; towns and villages in districts
      (gun) and wards of designated cities are prefixed with the higher-level name,
      like "宮古郡多良間村" (Tarama Village, Miyako District) or "札幌市中央区" (Chuo Ward, Sapporo).
      NULL in national total and prefecture rows
- name: population_total
  title:
    ja: 人口（人）
    en: Population (persons)
  description:
    ja: 人口（人）。2025年以降の外国人住民には在留カードの性別欄が空欄の住民が含まれ、その分だけ男女の合計より大きくなる（2026年で全国74人）
    en: Population (persons). From 2025 onward, foreign residents include residents
      whose sex field on the residence card is blank, so the total is larger than
      the sum of male and female by that number (74 persons nationwide in 2026)
- name: population_male
  title:
    ja: 男の人口（人）
    en: Male population (persons)
  description:
    ja: 男の人口（人）
    en: Male population (persons)
- name: population_female
  title:
    ja: 女の人口（人）
    en: Female population (persons)
  description:
    ja: 女の人口（人）
    en: Female population (persons)
- name: households
  title:
    ja: 世帯数（世帯）
    en: Number of households (households)
  description:
    ja: 世帯数（世帯）。日本人住民の区分では日本人住民のみの世帯と複数国籍の世帯の合計
    en: Number of households (households). In the Japanese resident category, the
      total of households of Japanese residents only and households with multiple
      nationalities
- name: births
  title:
    ja: 出生者数（人）
    en: Number of persons born (persons)
  description:
    ja: 出生者数（人）。1980年より前の年は収録が無く NULL
    en: Number of births (persons). Not recorded for years before 1980, so NULL
- name: deaths
  title:
    ja: 死亡者数（人）
    en: Number of fatalities (persons)
  description:
    ja: 死亡者数（人）。1980年より前の年は収録が無く NULL
    en: Number of fatalities (persons). Years before 1980 are not included and are
      NULL
- name: natural_change
  title:
    ja: 自然増減数（人）
    en: Natural change (persons)
  description:
    ja: 自然増減数（人）。出生者数 - 死亡者数
    en: Natural change (persons). Number of births - number of deaths
- name: moved_in_total
  title:
    ja: 転入者数 計（人）
    en: In-migrants, total (persons)
  description:
    ja: 転入者数の計（人）。1980年より前の年は収録が無く NULL
    en: Total number of in-migrants (persons). Years before 1980 are not included
      and are NULL
- name: moved_in_domestic
  title:
    ja: 転入者数 国内（人・2013年以降）
    en: In-migrants from within Japan (persons, 2013 onward)
  description:
    ja: 国内からの転入者数（人）。国内・国外の内訳が付くのは2013年以降で、それ以前は NULL
    en: Number of in-migrants from within Japan (persons). The domestic/overseas breakdown
      is available from 2013 onward; NULL before that
- name: moved_in_overseas
  title:
    ja: 転入者数 国外（人・2013年以降）
    en: In-migrants from abroad (persons, 2013 onward)
  description:
    ja: 国外からの転入者数（人）。国内・国外の内訳が付くのは2013年以降で、それ以前は NULL
    en: Number of in-migrants from overseas (persons). The domestic/overseas breakdown
      is available from 2013 onward; NULL before that
- name: moved_out_total
  title:
    ja: 転出者数 計（人）
    en: Out-migrants, total (persons)
  description:
    ja: 転出者数の計（人）。1980年より前の年は収録が無く NULL
    en: Total number of out-migrants (persons). Years before 1980 are not included
      and are NULL
- name: moved_out_domestic
  title:
    ja: 転出者数 国内（人・2013年以降）
    en: Out-migrants to within Japan (persons, 2013 onward)
  description:
    ja: 国内への転出者数（人）。国内・国外の内訳が付くのは2013年以降で、それ以前は NULL
    en: Number of out-migrants to within Japan (persons). The domestic/overseas breakdown
      is available from 2013 onward; NULL before that
- name: moved_out_overseas
  title:
    ja: 転出者数 国外（人・2013年以降）
    en: Out-migrants to abroad (persons, 2013 onward)
  description:
    ja: 国外への転出者数（人）。国内・国外の内訳が付くのは2013年以降で、それ以前は NULL
    en: Number of out-migrants to overseas (persons). The domestic/overseas breakdown
      is available from 2013 onward; NULL before that
- name: social_change
  title:
    ja: 社会増減数（人）
    en: Net migration (persons)
  description:
    ja: 社会増減数（人）。増減数 - 自然増減数にあたり、転入転出だけでなく職権記載・職権消除・帰化・国籍喪失といったその他の増減も含む。転入者数 - 転出者数とは一致しない
    en: Net social change in population (persons). Equals change - natural change,
      and includes not only move-ins and move-outs but also other changes such as
      ex officio registration, ex officio deletion, naturalization and loss of nationality.
      Does not match move-ins - move-outs
- name: other_added
  title:
    ja: 住民票記載数 その他（人）
    en: 'Resident records entered: other (persons)'
  description:
    ja: 住民票記載数のうち、転入・出生以外の計（人）。職権記載、帰化、国籍喪失などを含む
    en: Total of resident record entries other than in-migration and birth (persons).
      Includes ex officio entry, naturalization, loss of nationality, etc.
- name: other_removed
  title:
    ja: 住民票消除数 その他（人）
    en: 'Resident records deleted: other (persons)'
  description:
    ja: 住民票消除数のうち、転出・死亡以外の計（人）。職権消除、帰化、国籍喪失などを含む
    en: Total of resident record deletions other than out-migration and death (persons).
      Includes ex officio deletion, naturalization, loss of nationality, etc.
- name: total_added
  title:
    ja: 住民票記載数 計（人）
    en: 'Resident records entered: total (persons)'
  description:
    ja: 住民票記載数の計（人）。転入者数 + 出生者数 + その他
    en: Total number of resident record entries (persons). In-migrants + births +
      other
- name: total_removed
  title:
    ja: 住民票消除数 計（人）
    en: 'Resident records deleted: total (persons)'
  description:
    ja: 住民票消除数の計（人）。転出者数 + 死亡者数 + その他
    en: Total number of resident record deletions (persons). Out-migrants + deaths
      + other
- name: net_change
  title:
    ja: 増減数（人）
    en: Change in number (persons)
  description:
    ja: 増減数（人）。住民票記載数の計 - 住民票消除数の計
    en: Change in number (persons). Total entries in resident records - total deletions
      from resident records
---
# 住民基本台帳 人口・世帯数・人口動態

全国・都道府県・市区町村ごとの人口・世帯数と、その1年間の出生・死亡・転入・転出です。
国勢調査が5年に1度なのに対しこちらは毎年で、1968年から2026年まで途切れなく続きます。

| テーブル | 内容 | 主なカラム |
|---------|------|-----------|
| population_by_city_annual | 住民基本台帳に基づく人口・世帯数・人口動態（年次） | reference_date / resident_kind / area_level / area_code / population_total / households / births / deaths / moved_in_total / moved_out_total |
| population_by_age_and_city_annual | 住民基本台帳に基づく男女別・5歳階級別人口（年次、1995年以降） | reference_date / resident_kind / area_level / area_code / sex / age_from / age_to / population |

## 調査期日と動態の対象期間

`reference_date` は2014年以降が1月1日、2013年以前が3月31日です。人口動態はその期日の
直前1年間で、1月1日基準の年は前年1月1日から12月31日、3月31日基準の年は前年度4月1日から
当年3月31日にあたります。基準日の切り替えをまたぐ2013年と2014年の間だけ、動態の対象
期間が3か月重なります。

1979年以前は人口と世帯数だけで、出生・死亡・転入・転出は NULL です。転入・転出の
国内／国外の内訳が付くのは2013年以降です。

## 住民区分

`resident_kind` は総計（total）・日本人住民（japanese）・外国人住民（foreign）が同じ列に
縦に積まれています。絞らずに合計すると二重に数えます。

3区分に分かれるのは2013年以降です。2012年以前は住民基本台帳が日本人住民のみを対象と
していたため japanese だけになります（外国人住民は2012年7月の法改正で対象になりました）。
日本人住民の系列だけが1968年から連続します。

```sql
-- 全国人口の年次推移（日本人住民、1968年から連続）
SELECT year, population_total
FROM population_by_city_annual
WHERE area_level = 'national' AND resident_kind = 'japanese'
ORDER BY year;
```

## 地域の粒度

`area_level` は national（全国計）・prefecture（都道府県）・municipality（市区町村）です。
municipality の行には郡・政令指定都市の合計・その行政区も含まれるので、絞らずに合計すると
政令市とその区、郡とその町村を二重に数えます。日本全域をちょうど1回覆う集計には
`area_code` で soumu.code.municipalities を引き、`is_municipality` で絞ります。

```sql
-- 2026年1月1日時点で人口の多い市区町村（政令市は1団体、行政区は数えない）
SELECT p.prefecture, p.city_and_county, p.population_total
FROM population_by_city_annual p
JOIN municipality m ON m.area_code = p.area_code
WHERE p.year = 2026 AND p.resident_kind = 'total'
  AND p.area_level = 'municipality' AND m.is_municipality
ORDER BY p.population_total DESC
LIMIT 10;
```

`area_code` は `local_government_code`（全国地方公共団体コード・6桁）の先頭5桁で、census / boundary /
soumu.code.municipalities と同じ標準地域コードです。東京都の島しょ集計行と2009年の北方領土6村は
元データが団体コードを持たないため、`local_government_code` と `area_code` が NULL になります。

合併で消滅したコードは現行の soumu.code.municipalities に無いため、古い年ほど結合できない行が
増えます（2026年は2,226行すべてが結合でき、1995年は3,881行のうち1,857行）。この結合で
絞った合計が全国計とちょうど一致するのは2019年以降で、それより前は消滅したコードの分だけ
少なくなります。合併をまたいで接続するには code.municipality_changes を使いますが、機械可読な
履歴は2007年4月2日以降のみです。

`social_change`（社会増減数）は増減数から自然増減数を引いた値で、転入転出だけでなく
職権記載・職権消除・帰化・国籍喪失といったその他の増減も含みます。
`moved_in_total - moved_out_total` とは一致しません。

## 年齢階級別人口

`population_by_age_and_city_annual` は同じ調査の年齢階級別人口で、1995年から年次で続きます。
地域・性別・年齢階級ごとに1行で、`resident_kind` と `area_level` の意味と注意は
population_by_city_annual と同じです。`sex` は total（男女計）・male・female が縦に積まれます。

年齢階級は5歳刻みで、`age_from` が下限、`age_to` が上限（その年齢を含む）です。最上位の
階級は2014年までが80歳以上、2015年からが100歳以上で、`age_to` は NULL です。2015年以降の
年齢構成を2014年以前と比べるときは、80歳以上を合算してそろえます。

```sql
-- 2026年1月1日時点の世田谷区の年齢階級別人口（総計・男女計）
SELECT age_from, age_to, population
FROM population_by_age_and_city_annual
WHERE year = 2026 AND resident_kind = 'total' AND sex = 'total'
  AND local_government_code = '131121'
ORDER BY age_from;
```

年齢階級の合計は population_by_city_annual の人口と一致しないことがあります。年齢不詳の住民は
人口にだけ入ります。外国人住民は、男が1〜9人・女が1〜9人・男女計が49人以下のいずれかに
当たる市区町村の年齢階級別の値が非公表で、`population` が NULL になります。その市区町村を
含む都道府県・郡・政令市の行と、その市区町村の総計（total）の区分の行は非公表分を含みません。
全国の行は非公表分を含むので、外国人住民と総計の区分では都道府県の行の合計が全国の行と
一致しません（2026年の外国人住民で6,215人の差）。

出典: 総務省 住民基本台帳に基づく人口、人口動態及び世帯数。
https://www.soumu.go.jp/main_sosiki/jichi_gyousei/daityo/jinkou_jinkoudoutai-setaisuu.html

## 補足: resident_registry.population_by_city_annual

総計 = 日本人住民 + 外国人住民 は全行で成り立つ。

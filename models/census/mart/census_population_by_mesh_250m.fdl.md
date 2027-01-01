---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: census.population_by_mesh_250m
title:
  ja: 250mメッシュ別 人口・世帯（令和2年国勢調査）
  en: Population and households by 250 m mesh (2020 Population Census)
description:
  ja: '令和2年国勢調査の250mメッシュ別の人口と世帯を、年齢区分・世帯人員・家族類型など50区分で持つテーブルです。


    - 秘匿のメッシュは年齢などの内訳が0で、その人数は合算先のメッシュに含まれます。範囲で合計してから使ってください

    - mesh_code で boundary.mesh_250m_boundaries と、mesh_1km_code で boundary.mesh_1km_boundaries
    と結合します'
  en: 'The population and households of each 250 m mesh in the 2020 Population Census,
    in 50 categories such as age group, household size, and family type.


    - For suppressed meshes the breakdowns such as age are 0, and those people are
    included in the mesh they are merged into. Sum over an area before you use the
    values.

    - Join with boundary.mesh_250m_boundaries on mesh_code, and with boundary.mesh_1km_boundaries
    on mesh_1km_code.'
topics:
- e-stat
- 国勢調査
- メッシュ
- 地域メッシュ統計
- 人口
- 年齢
- 世帯
- GIS
temporal_coverage:
  start: '2020'
  end: '2020'
primary_key:
- mesh_code
- item_code
sources:
- e-stat
columns:
- name: mesh_code
  title:
    ja: 250mメッシュコード（10桁）
    en: 250m mesh code (10 digits)
  description:
    ja: 4分の1地域メッシュのコード（10桁）。上8桁が3次メッシュ（1km）、9桁目が2分の1地域メッシュ（500m）、10桁目が4分の1地域メッシュ（250m）の位置
    en: Code of the quarter regional mesh (10 digits). The upper 8 digits are the
      third-level mesh (1km), the 9th digit is the position of the half regional mesh
      (500m), and the 10th digit is the position of the quarter regional mesh (250m)
  entity: jp.mesh
- name: mesh_1km_code
  title:
    ja: 3次メッシュコード（8桁）
    en: 3rd-level mesh code (8 digits)
  description:
    ja: mesh_code の上8桁。境界データ mesh_1km の mesh_code と結合できる
    en: First 8 digits of mesh_code. Can be joined with mesh_code of the boundary
      data mesh_1km
  entity: jp.mesh
- name: mesh_80km_code
  title:
    ja: 1次メッシュコード（4桁）
    en: 1st-level mesh code (4 digits)
  description:
    ja: mesh_code の上4桁。統計表の配布単位で、約80km四方
    en: First 4 digits of mesh_code. Distribution unit of the statistical tables,
      about 80km square
  entity: jp.mesh
- name: item_code
  title:
    ja: 区分コード
    en: Category code
  description:
    ja: 年齢別人口・世帯の種類別世帯数等の区分コード（4桁）。0010 人口総数、0040 0〜14歳、0100 15〜64歳、0130 18歳以上、0160
      20歳以上、0190 65歳以上、0220 75歳以上、0310 外国人、0340 世帯総数など50区分。総数と内訳が同じ列に並ぶので、item_code
      を絞らずに value を合計すると重複する
    en: Code (4 digits) for categories such as population by age and number of households
      by type. 50 categories including 0010 total population, 0040 ages 0~14, 0100
      ages 15~64, 0130 18 and over, 0160 20 and over, 0190 65 and over, 0220 75 and
      over, 0310 foreigners, and 0340 total households. Totals and breakdowns are
      in the same column, so summing value without filtering item_code double-counts
  dimension: categorical
- name: category
  title:
    ja: 区分名
    en: Category name
  description:
    ja: item_code に対応する区分名（「人口（総数）」「１８歳以上人口　総数」など）
    en: Category name corresponding to item_code ("人口（総数）" (population, total), "１８歳以上人口　総数"
      (population aged 18 and over, total), etc.)
  dimension: categorical
- name: cat02
  title:
    ja: 秘匿・合算区分コード
    en: Suppression/aggregation category code
  description:
    ja: 1=無し、2=合算、3=秘匿。秘匿のメッシュは年齢などの内訳が0で、その人数は合算先（cat02=2）のメッシュの内訳に含まれる
    en: 1=none, 2=aggregated, 3=suppressed. Suppressed meshes have 0 in breakdowns
      such as age, and those persons are included in the breakdown of the mesh they
      are aggregated into (cat02=2)
  dimension: categorical
- name: suppression
  title:
    ja: 秘匿・合算区分名
    en: Suppression/aggregation category name
  description:
    ja: cat02 に対応する区分名（無し／合算／秘匿）
    en: Category name corresponding to cat02 ("無し" (none) / "合算" (combined) / "秘匿"
      (suppressed))
  dimension: categorical
- name: unit
  title:
    ja: 単位
    en: Unit
  description:
    ja: 人または世帯
    en: persons or households
- name: value
  title:
    ja: 値
    en: Value
  description:
    ja: 人口（人）または世帯数（世帯）。人口総数と世帯総数はすべての行を合計すると全国・地域の総数に一致する
    en: Population (persons) or number of households (households). Summing all rows
      of total population and total households matches the national or regional total
---
# 250mメッシュ別 人口・世帯

| テーブル | 内容 | 主なカラム |
|---------|------|-----------|
| population_by_mesh_250m | 250mメッシュ（4分の1地域メッシュ）別の人口と世帯（50区分・縦持ち） | mesh_code / mesh_1km_code / item_code / category / cat02 / value |

令和2年国勢調査の地域メッシュ統計「人口及び世帯」の 250m メッシュ版です。年齢区分
（0〜14歳・15〜64歳・18歳以上・20歳以上・65歳以上・75歳以上など）、外国人人口、
世帯人員別・家族類型別の世帯数など 50 区分を、`item_code` の区分ごとに 1 行で持ちます。
町丁目の年齢は 5 歳階級でしか区切れませんが、この表は 18 歳以上人口を持つので、
17 歳以下・18〜64 歳を出せます。全国で約 5,800 万行あります。

`mesh_code` は 10 桁で、上 8 桁（`mesh_1km_code`）が 3 次メッシュ（1km）のコードです。
境界データ `boundary.mesh_250m_boundaries` と `mesh_code` で、`boundary.mesh_1km_boundaries` と `mesh_1km_code` で結合できます。

## 秘匿と合算

`cat02` が 3（秘匿）のメッシュには、人口総数・男女別・世帯総数・一般世帯数だけが入り、
年齢などの内訳は 0 です。その人数は、2（合算）のメッシュの内訳に足し込まれています。
そのため合算のメッシュでは、内訳の合計が人口総数を上回ることがあります。

- 範囲で合計するときは、秘匿・合算の行も含めてそのまま足せば正しい値になります。
  人口総数をすべての行で合計すると、全国の総人口 126,146,099 人に一致します
- 1 メッシュごとに内訳を引き算する（17 歳以下 = 人口総数 − 18 歳以上 など）と、
  秘匿・合算のメッシュでずれます。`cat02 = '1'` のメッシュに絞るか、範囲で合計してから
  引き算してください

## 手元でだけ取り込むテーブル

このテーブルは毎日の更新（CI）では取り込みません。量が多く、CI のメモリに収まらないためです。
CI は前回ロードした分からテーブルを作り、変わった 1 次メッシュの分だけを書き直します。ロードした分がカタログに無いとき
（カタログを空から作り直した直後など）は、0 行のまま公開されます。そのときは、手元で
次の 2 つを順に回して取り込み直します。

```bash
# 1. e-Stat から取得して data/mesh/ に保存する。2〜3 時間かかる。止まっても続きから回せる
uv run --env-file .env python load_local_mesh.py fetch
# 2. 保存した分をロードし、250m のモデルだけビルドして公開する。数分で終わる
#    fdl は CI と同じく最新に上げてから回す
uv lock --upgrade-package fdl-cli && uv sync
FDL_TOKEN=... scripts/build.sh --env-file .env python load_local_mesh.py
```

2 は CI の Sync が走っていないときに回します。scripts/build.sh は始めた時点の公開バージョンから
作るので、途中で CI が公開すると fdl push が断られます。そのときは 2 だけ
回し直せば済みます。

出典: 総務省統計局 令和2年国勢調査に関する地域メッシュ統計。
https://www.e-stat.go.jp/

## 補足: census.population_by_mesh_1km

令和2年国勢調査の地域メッシュ統計のうち、1kmメッシュ（3次メッシュ）別の人口と世帯を縦持ちで収録する。
item_code が区分で、0010 が人口総数。
cat02 は秘匿・合算区分だが、人口総数（0010）の扱いは町丁・字等の集計と逆になる。
人口総数は、秘匿のメッシュも合算先のメッシュもそれぞれ実値を持ち、合算先に秘匿分は含まれない。
人口総数を cat02 を問わず合計すると、全国の総人口に一致する。
これを確かめたのは人口総数だけで、年齢などの内訳は確かめていない。
250mメッシュ（population_by_mesh_250m）では秘匿のメッシュの内訳が0で、その人数が合算先のメッシュの内訳に足し込まれている。

## 補足: census.population_by_mesh_250m

範囲で合計すれば正しいが、1メッシュごとに内訳を引き算すると秘匿・合算のメッシュでずれる。

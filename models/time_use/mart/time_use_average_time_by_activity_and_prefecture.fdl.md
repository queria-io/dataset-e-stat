---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: time_use.average_time_by_activity_and_prefecture
title:
  ja: 行動の種類・都道府県別の生活時間（睡眠・仕事・家事・育児など）
  en: Average time spent per day by activity and prefecture
description:
  ja: '社会生活基本調査（調査票Ａ）の、10歳以上の人が1日に各行動に使った平均時間を、曜日・男女・行動の種類・都道府県別に持つテーブルです。2006年から2021年まで5年ごとの4回分です。


    - 行動の種類には20区分と、1次・2次・3次活動の再掲の行があります

    - 曜日と男女には総数の行があるので、絞ってから使ってください

    - 標本調査の推定値なので、都道府県の小さな差は誤差の範囲のことがあります'
  en: 'The average time per day that people aged 10 and over spent on each activity,
    from the Survey on Time Use and Leisure Activities (Questionnaire A), by day of
    the week, sex, activity, and prefecture. It covers 4 surveys, every 5 years from
    2006 to 2021.


    - Activities have 20 categories, plus subtotal rows for primary, secondary, and
    tertiary activities.

    - Day types and sexes include total rows, so filter them first.

    - Values are estimates from a sample survey, so small differences between prefectures
    can be within the margin of error.'
topics:
- e-stat
- 社会生活基本調査
- 生活時間
- 睡眠時間
- 家事
- 育児
- 介護
- 仕事時間
- 通勤時間
primary_key:
- year
- area_code
- day_type_code
- sex_code
- activity_code
sources:
- id: dbview-0003003341
  url: https://www.e-stat.go.jp/dbview?sid=0003003341
- id: dbview-0003003333
  url: https://www.e-stat.go.jp/dbview?sid=0003003333
- id: dbview-0003003340
  url: https://www.e-stat.go.jp/dbview?sid=0003003340
- id: dbview-0003066915
  url: https://www.e-stat.go.jp/dbview?sid=0003066915
- id: dbview-0003198750
  url: https://www.e-stat.go.jp/dbview?sid=0003198750
- id: dbview-0003198751
  url: https://www.e-stat.go.jp/dbview?sid=0003198751
- id: dbview-0003198752
  url: https://www.e-stat.go.jp/dbview?sid=0003198752
- id: dbview-0003457336
  url: https://www.e-stat.go.jp/dbview?sid=0003457336
- id: dbview-0003457337
  url: https://www.e-stat.go.jp/dbview?sid=0003457337
- id: dbview-0003457339
  url: https://www.e-stat.go.jp/dbview?sid=0003457339
- id: dbview-0003457341
  url: https://www.e-stat.go.jp/dbview?sid=0003457341
columns:
- name: year
  title:
    ja: 調査年
    en: Survey year
  description:
    ja: 西暦4桁。2006・2011・2016・2021 の5年ごと
    en: 'Four-digit year: 2006, 2011, 2016, or 2021'
- name: area_code
  title:
    ja: 地域コード
    en: Area code
  description:
    ja: 標準地域コード（5桁）。00000=全国、XX000=都道府県
    en: Five-digit standard area code. 00000 is the whole country and XX000 is a prefecture
  entity: jp.city
- name: area_name
  title:
    ja: 地域名
    en: Area name
  description:
    ja: area_code に対応する名称（全国、北海道 など）
    en: Name for area_code in Japanese
- name: area_kind
  title:
    ja: 地域の段
    en: Area level
  description:
    ja: national=全国、prefecture=都道府県
    en: national or prefecture
- name: prefecture_code
  title:
    ja: 都道府県コード
    en: Prefecture code
  description:
    ja: area_code の先頭2桁。全国は NULL
    en: First two digits of area_code. NULL for the whole country
  entity: jp.prefecture
- name: day_type_code
  title:
    ja: 曜日コード
    en: Day type code
  description:
    ja: 1=週全体、2=平日、3=土曜日、4=日曜日
    en: 1 = whole week, 2 = weekday, 3 = Saturday, 4 = Sunday
- name: day_type
  title:
    ja: 曜日
    en: Day type
  description:
    ja: day_type_code の名称。週全体の平均時間は、平日を5、土曜日と日曜日を1ずつの重みで平均した値
    en: Name for day_type_code. Whole-week times weight weekdays by 5 and Saturday
      and Sunday by 1 each
- name: sex_code
  title:
    ja: 男女コード
    en: Sex code
  description:
    ja: 0=総数、1=男、2=女
    en: 0 = total, 1 = male, 2 = female
- name: sex
  title:
    ja: 男女
    en: Sex
  description:
    ja: sex_code の名称
    en: Name for sex_code in Japanese
- name: activity_code
  title:
    ja: 行動の種類コード
    en: Activity code
  description:
    ja: 01〜20=行動の種類、R1〜R3=1次・2次・3次活動の再掲。どの年も2016年と2021年の統計表の符号にそろえてある
    en: 01-20 are activities and R1-R3 are subtotals. All years use the codes of the
      2016 and 2021 tables
- name: activity
  title:
    ja: 行動の種類
    en: Activity
  description:
    ja: activity_code の名称。2011年以降の名称にそろえてあり、14 は2006年の表では「学習・研究（学業以外）」
    en: Name for activity_code in Japanese. All years use the names from 2011 onward
- name: activity_category
  title:
    ja: 活動の区分
    en: Activity category
  description:
    ja: primary=1次活動（睡眠など、01〜03）、secondary=2次活動（仕事や家事など、04〜10）、tertiary=3次活動（自由時間など、11〜20）
    en: primary (such as sleep, 01-03), secondary (such as work, 04-10), or tertiary
      (such as leisure, 11-20)
- name: is_subtotal
  title:
    ja: 再掲か
    en: Is a subtotal
  description:
    ja: R1〜R3 の行は true。行動の種類を足すときは false の行だけを使う
    en: True for R1-R3. Use only rows with false when you add up activities
- name: average_minutes
  title:
    ja: 総平均時間
    en: Average time
  description:
    ja: その行動をしなかった人も含めた、1人1日当たりの平均時間（分）。20区分の和は1,440分（四捨五入で最大4分ずれる）
    en: Minutes per person per day, including people who did not do the activity.
      The 20 activities add up to about 1,440
- name: participant_average_minutes
  title:
    ja: 行動者平均時間
    en: Average time of participants
  description:
    ja: その行動をした人だけの、1人1日当たりの平均時間（分）
    en: Minutes per person per day among people who did the activity
- name: participation_rate
  title:
    ja: 行動者率
    en: Participation rate
  description:
    ja: その日にその行動をした人の割合（％）
    en: Percentage of people who did the activity on the day
- name: sample_size
  title:
    ja: 標本数
    en: Sample size
  description:
    ja: 集計に使った標本の数。週全体は平日・土曜日・日曜日の合計。どの行動の行にも同じ値が入る
    en: Number of samples used. The whole week is the sum of the day types. The same
      value is in every activity row
- name: population_thousands
  title:
    ja: 推定人口
    en: Estimated population
  description:
    ja: 10歳以上の推定人口（千人）。どの行動の行にも同じ値が入る
    en: Estimated population aged 10 and over, in thousands. The same value is in
      every activity row
---
# 社会生活基本調査 行動の種類別の生活時間

10歳以上の人が1日を何に使ったかを、曜日・男女・行動の種類（20区分と再掲3区分）・都道府県別に収録します。テーブルは `e_stat.time_use.average_time_by_activity_and_prefecture`。2006・2011・2016・2021年の4回分、52,992行です。

出典: [総務省統計局 社会生活基本調査](https://www.e-stat.go.jp/statistics/00200533)（調査票Ａ、曜日・男女・行動の種類別の総平均時間・行動者平均時間・行動者率）

## 男女の家事関連時間を比べる

家事関連時間は、家事（07）・介護・看護（08）・育児（09）・買い物（10）の合計です。

```sql
SELECT year, sex, sum(average_minutes) AS housework_minutes
FROM e_stat.time_use.average_time_by_activity_and_prefecture
WHERE area_code = '00000' AND day_type_code = '1' AND sex_code <> '0'
  AND activity_code IN ('07', '08', '09', '10')
GROUP BY year, sex
ORDER BY year, sex;
```

全国の週全体の平均は、男が2006年の38分から2021年の51分、女が215分から204分になりました。

## 3つの指標の使い分け

| 列 | 内容 |
| --- | --- |
| `average_minutes` | その行動をしなかった人も含めた平均。行動の種類を足せる |
| `participant_average_minutes` | その行動をした人だけの平均。行動の種類を足せない |
| `participation_rate` | その日にその行動をした人の割合 |

土曜日と日曜日は、総平均時間が行動者平均時間 × 行動者率 ÷ 100 とほぼ一致します。週全体と平日は曜日ごとの値の平均なので、最大で11分ほどずれます。

## 総数と再掲が同じ列に並ぶ

曜日の週全体（`1`）、男女の総数（`0`）、行動の種類の再掲（`R1`〜`R3`）が、内訳と同じ列に入っています。行動の種類を足すときは `NOT is_subtotal` で絞ります。20区分の合計は1,440分ですが、四捨五入のため最大4分ずれます。

## 標本調査の推定値

都道府県・男女・曜日で分けた標本数は最小で737です。`sample_size` を見て、都道府県の数分の差を順位として読まないようにしてください。

## 収録していないもの

15歳以上だけの表、人口集中地区・大都市圏・都市階級別、年齢・就業状態・ライフステージ別の生活時間はありません。

## 趣味やスポーツなどの行動者率

学習・スポーツ・趣味・ボランティア活動・旅行の種類ごとに、過去1年間にした人の割合（2021年）を次の3テーブルに持ちます。

- `e_stat.time_use.leisure_participation_by_age_and_area`: 男女・年齢・地域別（都道府県、14地域、大都市圏、都市階級）
- `e_stat.time_use.leisure_participation_by_employment_status_and_prefecture`: 男女・就業状態・年齢・都道府県別
- `e_stat.time_use.leisure_participation_by_occupation_and_prefecture`: 男女・職業・都道府県別

---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: patient_survey.patient_rates_by_disease_and_prefecture
title:
  ja: 傷病分類別・都道府県別の受療率（令和5年患者調査）
  en: Patient rates by disease classification and prefecture (2023 Patient Survey)
description:
  ja: '患者調査（令和5年）の受療率（人口10万対）を、傷病分類・都道府県・入院－外来と施設の種類別に持つテーブルです。全国と47都道府県が入ります。


    - 調査は標本調査で、都道府県別の推計値には標本誤差があります。県どうしの小さな差や、傷病分類を細かく絞った値の差は、誤差の範囲に入ることがあります

    - 令和5年（2023年）の1回分だけです。3年ごとの調査の過去の年は、統計表の構成が違うので入っていません

    - 傷病分類は総数・大分類・再掲が同じ列に並びます。合計するときは disease_kind で絞ってください

    - 受療率は整数に丸められた値です。大分類の和は総数と、施設の種類の和は入院・外来の総数と、丸め誤差の分だけずれることがあります（実測の最大は大分類で5、施設の種類で1）'
  en: 'The patient rates (per 100,000 population) of the 2023 Patient Survey, by disease
    classification, prefecture, and inpatient or outpatient and facility type. It
    has the nation and the 47 prefectures.


    - The survey is a sample survey, so the estimates by prefecture have sampling
    errors. Small differences between prefectures, and differences in values for narrowly
    filtered disease classifications, can be within the margin of error.

    - Only the 2023 survey is included. Past years of this survey, which is conducted
    every 3 years, are not included because the structure of the statistical tables
    differs.

    - Totals, major groups, and reprinted items of the disease classification are
    in the same column. Filter by disease_kind when you sum.

    - Patient rates are rounded to integers. The sum of the major groups can differ
    from the total, and the sum of the facility types from the inpatient and outpatient
    total, by rounding errors (the observed maximum is 5 for major groups and 1 for
    facility types).'
topics:
- e-stat
- 患者調査
- 受療率
- 傷病分類
- 入院
- 外来
- 医療
- 都道府県
primary_key:
- disease_code
- prefecture_code
- care_code
- facility_type
- year
sources:
- id: dbview-0004026105
  url: https://www.e-stat.go.jp/dbview?sid=0004026105
columns:
- name: disease_code
  title:
    ja: 傷病分類コード
    en: Injury and disease classification code
  description:
    ja: e-Stat の傷病分類コード（1〜60）。1=総数、大分類と再掲が並ぶ。ICD-10 のコードではない
    en: Injury and disease classification code of e-Stat (1-60). 1=total; major categories
      and re-listed items are both included. Not an ICD-10 code
  dimension: categorical
- name: disease_kind
  title:
    ja: 傷病分類の種別
    en: Injury and disease classification type
  description:
    ja: total=総数、chapter=傷病大分類（再掲を除く21区分）、reentry=大分類の内訳として再掲された傷病。reentry は chapter
      に含まれるので、chapter と reentry を足すと二重に数える
    en: total=total, chapter=major disease category (21 categories excluding restated
      ones), reentry=diseases restated as a breakdown of a major category. reentry
      is included in chapter, so adding chapter and reentry double counts
  dimension: categorical
- name: chapter_no
  title:
    ja: 傷病大分類の番号
    en: Injury and disease major category number
  description:
    ja: 傷病大分類の番号。1〜19・21・22（20 は無い）。再掲は属する大分類の番号。総数は NULL
    en: Number of the major injury and disease classification. 1 to 19, 21 and 22
      (there is no 20). For re-listed entries, the number of the major classification
      they belong to. NULL for the total
  dimension: categorical
- name: chapter_name
  title:
    ja: 傷病大分類名
    en: Injury and disease major category name
  description:
    ja: 傷病大分類の名称。再掲は属する大分類の名称。総数は「総数」
    en: Name of the major injury and disease classification. For re-listed entries,
      the name of the major classification they belong to. For the total, "総数" (total)
  dimension: categorical
- name: disease_name
  title:
    ja: 傷病名
    en: Injury or disease name
  description:
    ja: 傷病の名称。chapter は大分類の名称、reentry は再掲の傷病名（糖尿病・脳血管疾患・悪性新生物＜腫瘍＞など）、total は「総数」
    en: Name of the injury or disease. For chapter, the major classification name;
      for reentry, the name of the re-listed disease ("糖尿病" (diabetes), "脳血管疾患" (cerebrovascular
      disease), "悪性新生物＜腫瘍＞" (malignant neoplasms), etc.); for total, "総数" (total)
  dimension: categorical
- name: prefecture_code
  title:
    ja: 都道府県コード
    en: Prefecture code
  description:
    ja: JIS の都道府県コード（2桁）。00=全国。soumu.code と同じ体系
    en: JIS prefecture code (2 digits). 00=nationwide. Same system as soumu.code
  dimension: categorical
  entity: jp.prefecture
- name: prefecture
  title:
    ja: 都道府県名
    en: Prefecture name
  description:
    ja: 都道府県名。「東京」「北海道」のように都府県の語を付けない原典の表記。全国は「全国」
    en: Prefecture name. Notation of the original without the words for to, fu and
      ken, such as "東京" (Tokyo) and "北海道" (Hokkaido). Nationwide is "全国" (nationwide)
  dimension: categorical
- name: care_code
  title:
    ja: 入院－外来・施設の種類コード
    en: Inpatient/outpatient and facility type code
  description:
    ja: 1=入院（総数）、2=入院（病院）、3=入院（一般診療所）、4=外来（総数）、5=外来（病院）、6=外来（一般診療所）、7=外来（歯科診療所）
    en: 1=inpatient (total), 2=inpatient (hospitals), 3=inpatient (general clinics),
      4=outpatient (total), 5=outpatient (hospitals), 6=outpatient (general clinics),
      7=outpatient (dental clinics)
  dimension: categorical
- name: care_type
  title:
    ja: 入院－外来
    en: Inpatient/outpatient
  description:
    ja: 入院か外来か。入院と外来は別の指標で、足しても意味のある値にならない
    en: Whether inpatient or outpatient. Inpatient and outpatient are separate indicators,
      and adding them does not give a meaningful value
  dimension: categorical
- name: facility_type
  title:
    ja: 施設の種類
    en: Type of facility
  description:
    ja: 総数・病院・一般診療所・歯科診療所。総数は施設の種類の和。入院に歯科診療所の区分は無い
    en: Total, hospitals, general clinics, dental clinics. Total is the sum of facility
      types. There is no dental clinic category for inpatients
  dimension: categorical
- name: year
  title:
    ja: 調査年
    en: Survey year
  description:
    ja: 調査年（西暦）。令和5年の2023だけ
    en: Survey year (Western calendar). Only 2023, Reiwa 5
- name: rate_per_100k
  title:
    ja: 受療率（人口10万対）
    en: Patient rate (per 100,000 population)
  description:
    ja: 調査日に医療施設で受療した推計患者数を人口10万人当たりにした値。整数に丸められている。原典が「-」（該当なし）や「･」（調査していない区分）とした2割強のセルは
      NULL
    en: Estimated number of patients who received care at medical facilities on the
      survey day, per 100,000 population. Rounded to an integer. The slightly more
      than 20% of cells that are "-" (not applicable) or "･" (category not surveyed)
      in the original are NULL
---
# 患者調査 傷病分類別・都道府県別の受療率

| テーブル | 内容 | 主なカラム |
|---------|------|-----------|
| patient_rates_by_disease_and_prefecture | 令和5年患者調査の受療率（人口10万対）。傷病分類60区分 × 全国と47都道府県 × 入院－外来・施設の種類7区分 | disease_code / disease_kind / chapter_no / chapter_name / disease_name / prefecture_code / prefecture / care_code / care_type / facility_type / year / rate_per_100k |

厚生労働省の患者調査（令和5年・都道府県編 第37表）の受療率を取り込んでいます。調査日に医療施設で受療した
推計患者数を、人口10万人当たりにした値です。入院は病院と一般診療所、外来は病院・一般診療所・歯科診療所に
分かれ、傷病は大分類（21区分）とその内訳として再掲された傷病（糖尿病・脳血管疾患・悪性新生物など）が入ります。

```sql
-- 外来の受療率が高い県と低い県（傷病分類の総数）
SELECT prefecture, rate_per_100k
FROM e_stat.patient_survey.patient_rates_by_disease_and_prefecture
WHERE disease_kind = 'total' AND care_code = '4' AND prefecture_code <> '00'
ORDER BY rate_per_100k DESC
LIMIT 3;
```

外来の総数は和歌山が6,846、香川が6,807、愛媛が6,598で高く、最も低い沖縄は4,528です（全国は5,850）。
入院の総数（care_code = '1'）は高知が1,785、鹿児島が1,743、長崎が1,651で高く、神奈川が665、東京が671、
埼玉が702で低くなります（全国は945）。

```sql
-- 糖尿病の外来の受療率（全国と東京・鹿児島）
SELECT prefecture, rate_per_100k
FROM e_stat.patient_survey.patient_rates_by_disease_and_prefecture
WHERE disease_name = '糖尿病' AND care_code = '4' AND prefecture_code IN ('00', '13', '46')
ORDER BY prefecture_code;
```

## 標本調査なので小さな差は誤差に入る

患者調査は医療施設を抽出して調べる標本調査で、この表の値は推計です。都道府県別の値には標本誤差があり、
県どうしの小さな差や、再掲の傷病のように対象の少ない区分の差は、誤差の範囲に入ることがあります。
相対標準誤差はこのテーブルに入っていません。順位の差を述べるときは、差の大きさを見てから使ってください。

## 傷病分類の総数・大分類・再掲

disease_kind が total の行は全傷病の総数、chapter の行は傷病大分類（21区分）、reentry の行は大分類の
内訳として再掲された傷病です。再掲は大分類に含まれるので、chapter と reentry を足すと二重に数えます。
chapter の受療率の和は total と、丸めの分だけずれます（実測の最大は5）。入院・外来の総数と施設の種類の和も
同じで、実測の最大は1です。NULL のセルは0として足しています。

## NULL のセル

原典が「-」（該当なし）か「･」（調査していない区分）としたセルは NULL です。全20,160セルのうち15,153セルに値があります。
入院の歯科診療所の区分は無く、入院（一般診療所）と外来（歯科診療所）に NULL が多くなります。

## 令和5年の1回分だけ

患者調査は3年ごとの調査で、この表は令和5年（2023年）の1回分です。過去の年は統計表の構成が違うので入っていません。
次の調査の結果は、別の統計表として公開されます。

出典: 厚生労働省 患者調査 令和5年 都道府県編。
https://www.e-stat.go.jp/stat-search/files?toukei=00450022

## 補足: patient_survey.patient_rates_by_disease_and_prefecture

令和5年患者調査の受療率（人口10万対）。傷病分類（総数・大分類・再掲）× 全国と47都道府県 × 入院－外来・施設の種類で1行。
標本調査の推計値で、整数に丸められている。原典の「-」「･」は NULL。調査年は2023の1回分だけ。

---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: patient_survey.patients_by_icd10_code
title:
  ja: ICD-10 のコード別の患者数（令和5年患者調査）
  en: Patients by ICD-10 code (2023 Patient Survey)
description:
  ja: |-
    患者調査（令和5年）の総患者数と1日あたりの推計患者数を、傷病基本分類（ICD-10 の4桁までのコード）別に全国で持つテーブルです。1行が1つのコードです。

    - 3桁分類や中間分類の患者数は、category_code でまとめて合計します。小さな値は丸めで0になるので、合計は公表の総数より少し小さくなります
    - 標本調査の推計値で、100人単位に丸められています。0 は50人未満、NULL は該当なしです
    - 歯科の傷病・妊娠の管理・健診・予防接種などは、ICD-10 でなく患者調査の独自のコード（PA で始まる）に入ります
  en: |-
    The total number of patients and the estimated number of patients per day in the 2023 Patient Survey, for the nation, by basic disease classification (ICD-10 codes of up to 4 characters). Each row is one code.

    - For 3-character categories and blocks, group by category_code and sum. Small values are rounded to 0, so the sums are slightly smaller than the published totals.
    - The values are estimates from a sample survey, rounded to the nearest 100. 0 means fewer than 50 patients, and NULL means no cases.
    - Dental diseases, pregnancy care, checkups, vaccinations, and similar are under the survey's own codes (starting with PA), not ICD-10 codes.
topics:
  - e-stat
  - 患者調査
  - 患者数
  - 総患者数
  - 傷病分類
  - ICD-10
  - 病気
  - 入院
  - 外来
primary_key: [icd10_code]
sources:
  - id: dbview-0004025951
    url: https://www.e-stat.go.jp/dbview?sid=0004025951
  - id: dbview-0004026066
    url: https://www.e-stat.go.jp/dbview?sid=0004026066
columns:
  - name: year
    title: 調査年
    description: 調査年（西暦）。令和5年の2023だけ
  - name: icd10_code
    title: ICD-10 のコード
    description: 傷病基本分類のコード（E11.9 など、2013年版準拠）。code.icd10_categories とは、その code から † と * を除いて結合する。PA で始まるものは独自のコード
  - name: category_code
    title: 3桁分類のコード
    description: ICD-10 の3桁分類のコード（E11 など）。PA で始まるコードでは NULL
  - name: disease_name
    title: 傷病名
    description: 傷病基本分類の名称
  - name: total_patients
    title: 総患者数
    description: 調査日に受診していない人も含めた、継続して医療を受けている患者数の推計（人）。入院患者数・初診外来患者数と、再来外来患者数に平均診療間隔と7分の6をかけた値の和
  - name: patients_per_day
    title: 推計患者数
    description: 調査日の1日に入院か外来で医療施設を利用した患者数の推計（人）。入院と外来の和
  - name: inpatients_per_day
    title: 推計入院患者数
    description: 調査日に入院していた患者数の推計（人）
  - name: outpatients_per_day
    title: 推計外来患者数
    description: 調査日に外来で受診した患者数の推計（人）。初診と再来の和
  - name: first_visit_outpatients_per_day
    title: 推計初診外来患者数
    description: 外来のうち初診の患者数の推計（人）
  - name: return_visit_outpatients_per_day
    title: 推計再来外来患者数
    description: 外来のうち再来の患者数の推計（人）
  - name: average_visit_interval_days
    title: 平均診療間隔
    description: 再来の患者の、前回の診療日から調査日までの平均日数（日）。間隔が99日以上の患者を除いて計算されている
---
# 患者調査 ICD-10 のコード別の患者数

厚生労働省の患者調査（令和5年・全国編 第58表と第160表）の患者数を、傷病基本分類のコード別に取り込んでいます。
コードは ICD-10（2013年版）準拠で、4桁までの8,236区分と、患者調査の独自の24区分です。

```sql
-- 総患者数の多い病気（3桁分類）と、同じ年の死亡数
SELECT p.category_code, c.name, sum(p.total_patients) AS total_patients, any_value(d.deaths) AS deaths
FROM e_stat.patient_survey.patients_by_icd10_code AS p
JOIN e_stat.code.icd10_categories AS c
  ON c.revision = 2013 AND c.level = 'category' AND c.code = p.category_code
LEFT JOIN e_stat.vital_statistics.deaths_by_icd10_code_annual AS d
  ON d.year = p.year AND d.level = 'category' AND d.icd10_code = p.category_code
GROUP BY p.category_code, c.name
ORDER BY total_patients DESC
LIMIT 5;
```

高血圧症（I10）が1,609万人で最も多く、脂質異常症（E78）が459万人、2型糖尿病（E11）が364万人と続きます。

## 総患者数と推計患者数

推計患者数は、調査日の1日に入院か外来で医療施設を利用した人の数です。総患者数は、調査日に受診していない人も
含めて、継続して医療を受けている人の数を推計した値です。病気ごとの患者の数を比べるときは総患者数を使います。

## 丸めと NULL

原典は千人単位で小数1桁までの値なので、100人単位に丸められています。0 は50人未満、NULL は原典が「-」
（該当なし）としたコードです。コードを合計した値は、丸めの分だけ公表の総数とずれます。推計患者数の全コードの
合計は842万人で、公表の総数は845万人です。

## 分類の使い方

患者調査は、原因の病気（† の付くコード）で数えます。症状の出た臓器のコード（* の付くコード）は使わないので、
行がありません。骨折など（S02.0 など17の3桁分類）は、`code.icd10_categories` に5桁の細分だけがあり4桁の行が
ありません。名称の結合には `category_code` を使ってください。

出典: 厚生労働省 患者調査 令和5年 全国編。
https://www.e-stat.go.jp/stat-search/files?toukei=00450022

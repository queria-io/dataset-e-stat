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

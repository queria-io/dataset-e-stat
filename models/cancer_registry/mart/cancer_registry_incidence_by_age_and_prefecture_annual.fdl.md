---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: cancer_registry.incidence_by_age_and_prefecture_annual
title:
  ja: 都道府県別・年齢階級別のがん罹患数（全国がん登録）
  en: Cancer incidence by prefecture and age group (National Cancer Registry)
description:
  ja: '厚生労働省の全国がん登録から、その年に新しくがんと診断された数（罹患数）を、部位・性別・都道府県・5 歳階級別に 2016 年から持つテーブルです。上皮内がんは含みません。


    - 罹患数は患者の数ではありません。同じ人に別のがんが見つかると、それぞれを数えます

    - 部位は重なります。全部位（C00-C96）はほかの部位の合計を含み、大腸は結腸と直腸の、子宮は子宮頸部と子宮体部を含む合計です

    - 性別は male・female・total の行が並びます。足し合わせるときはどれか 1 つに絞ってください'
  en: 'The number of cancers newly diagnosed in each year (incidence) from the National
    Cancer Registry of the Ministry of Health, Labour and Welfare, by site, sex, prefecture,
    and 5-year age group since 2016. Carcinoma in situ is not included.


    - Incidence is not the number of patients. When a different cancer is found in
    the same person, each one is counted.

    - Sites overlap. All sites (C00-C96) includes the other sites. Colorectum is the
    sum of colon and rectum, and uterus includes cervix uteri and corpus uteri.

    - Rows for male, female, and total are in the same column. Filter to one of them
    before you add up values.'
topics:
- e-stat
- 全国がん登録
- がん
- 悪性新生物
- 罹患数
- 病気
- 都道府県
- 年齢階級
sources:
- files-00450173
columns:
- name: year
  title:
    ja: 診断年
    en: Year of diagnosis
  description:
    ja: がんと診断された年（西暦4桁）
    en: Year in which the cancer was diagnosed (4 digits)
- name: site_code
  title:
    ja: 部位の ICD-10 コード
    en: ICD-10 code of the site
  description:
    ja: 部位の範囲を表す ICD-10 のコード（胃は C16、大腸は C18-C20、腎・尿路は C64-C66 C68）
    en: ICD-10 codes covered by the site (C16 for stomach, C18-C20 for colorectum,
      C64-C66 C68 for kidney and urinary tract)
- name: site
  title:
    ja: 部位
    en: Site
  description:
    ja: がんの部位（全部位、胃、大腸、肺、乳房 など26区分）。腎・尿路は膀胱を含まない
    en: Cancer site in Japanese, 26 categories such as 全部位 (all sites), 胃 (stomach),
      大腸 (colorectum), 肺 (lung), and 乳房 (breast). 腎・尿路 (kidney and urinary tract)
      excludes the bladder
- name: sex
  title:
    ja: 性別
    en: Sex
  description:
    ja: male=男、female=女、total=総数（性別不詳を含む）。子宮・卵巣は female と total、前立腺は male と total
      だけ
    en: male, female, or total (including unknown sex). Uterus and ovary have only
      female and total, and prostate has only male and total
- name: area_code
  title:
    ja: 地域コード
    en: Area code
  description:
    ja: 地域コード（5桁）。00000=全国、XX000=都道府県。外国と不詳は NULL
    en: Area code (5 digits). 00000 is Japan and XX000 is a prefecture. NULL for foreign
      and unknown addresses
- name: area_name
  title:
    ja: 地域名
    en: Area name
  description:
    ja: 診断時の住所の地域名（全国、北海道、青森県 など、外国、不詳）
    en: 'Name of the area of the address at diagnosis, in Japanese: 全国 (Japan), prefectures,
      外国 (foreign), and 不詳 (unknown)'
- name: prefecture_code
  title:
    ja: 都道府県コード
    en: Prefecture code
  description:
    ja: 都道府県コード（2桁）。01=北海道〜47=沖縄県。全国・外国・不詳は NULL
    en: Prefecture code (2 digits), from 01 for Hokkaido to 47 for Okinawa. NULL for
      Japan, foreign, and unknown addresses
  entity: jp.prefecture
- name: age_from
  title:
    ja: 年齢の下限
    en: Lower age limit
  description:
    ja: 診断時の年齢の階級の下限（歳）。0 から 100 までの5歳きざみ。年齢不詳は NULL
    en: Lower limit of the age group at diagnosis, in steps of 5 years from 0 to 100.
      NULL for unknown age
- name: age_to
  title:
    ja: 年齢の上限
    en: Upper age limit
  description:
    ja: 診断時の年齢の階級の上限（歳）。100歳以上と年齢不詳は NULL
    en: Upper limit of the age group at diagnosis. NULL for 100 years and over and
      for unknown age
- name: new_cases
  title:
    ja: 罹患数
    en: New cases
  description:
    ja: その年に新しく診断されたがんの数。上皮内がんを除く
    en: Number of cancers newly diagnosed in the year, excluding carcinoma in situ
- name: source_sha256
  title:
    ja: 元のファイル
    en: Source file
  description:
    ja: この行を作った Excel ファイルの sha256。source_files の sha256 と結合すると、取得した URL と日時を確認できる
    en: sha256 of the Excel file this row was built from. Join it with sha256 in source_files
      to see the URL and retrieval time
---
# 都道府県別・年齢階級別のがん罹患数（全国がん登録）

厚生労働省の全国がん登録の「年齢階級別罹患数：都道府県別、性別」（22-A、上皮内がんを除く）を、2016 年から収録しています。

```sql
-- 2023 年の大腸がんの、70 歳代の人の罹患数が多い都道府県
SELECT area_name, sum(new_cases) AS new_cases
FROM e_stat.cancer_registry.incidence_by_age_and_prefecture_annual
WHERE year = 2023 AND site = '大腸' AND sex = 'total'
  AND prefecture_code IS NOT NULL AND age_from BETWEEN 70 AND 79
GROUP BY area_name
ORDER BY new_cases DESC
LIMIT 5;
```

## 数え方

罹患数は、その年に新しく診断されたがんの数です。がんにかかっている人の数ではなく、治療中の人や治った人の数も分かりません。
1 人に 2 種類のがんが見つかると 2 と数えます。病院などの届出と死亡の情報から集めています。

都道府県を比べるときは、年齢の違いに注意してください。高齢の人が多い都道府県ほど罹患数も人口あたりの率も高くなります。
年齢階級ごとの率を計算するには、`resident_registry.population_by_age_and_city_annual` の人口で割ります。

## 部位

26 区分の部位は重なっています。全部位（C00-C96）はほかのすべてを含み、大腸（C18-C20）は結腸（C18）と直腸（C19-C20）の合計です。
子宮（C53-C55）は子宮頸部（C53）と子宮体部（C54）のほかに、部位の決まらない子宮がん（C55）を含みます。
全部位には、26 区分に無い部位のがんも入っています。

## 地域と年齢

都道府県は診断されたときの住所です。都道府県・外国・不詳を足した数は、全国の行より少し多くなります
（全部位で最大 0.11%）。全国の数を使うときは、足さずに `area_code = '00000'` の行を使ってください。
年齢の不詳は `age_from` と `age_to` が NULL の行です。

出典: 厚生労働省「全国がん登録 罹患数・率」（e-Stat）を Queria が加工して作成。

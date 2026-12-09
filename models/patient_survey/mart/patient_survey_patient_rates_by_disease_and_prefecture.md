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

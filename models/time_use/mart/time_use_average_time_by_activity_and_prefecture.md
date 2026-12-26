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

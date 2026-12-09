# 住宅・土地統計調査 空き家数

| テーブル | 内容 | 主なカラム |
|---------|------|-----------|
| vacant_homes_by_city | 空き家数を空き家の種類（4区分）・腐朽破損の有無・住宅の建て方・建物の構造で分けた表。全国・都道府県・市区町村。2023年 | area_code / area_name / area_level / parent_area / vacancy_type_code / vacancy_type / decay_code / decay / building_type_code / building_type / structure_code / structure / vacant_homes |

令和5年住宅・土地統計調査の統計表 0004021631 です。市区町村の行は全市・特別区・政令指定都市の区と、
人口1万5千人以上の町村などだけで、全町村は載りません。標本調査の推定値で、10戸単位に丸めてあります。

```sql
-- 賃貸用の空き家が空き家全体に占める割合が高い市区町村
SELECT area_code, area_name,
    round(100.0 * sum(vacant_homes) FILTER (WHERE vacancy_type_code = '2')
        / sum(vacant_homes) FILTER (WHERE vacancy_type_code = '0'), 1) AS rental_pct
FROM e_stat.housing_survey.vacant_homes_by_city
WHERE decay_code = '0' AND building_type_code = '0' AND structure_code = '0'
    AND ((area_level = 'municipality' AND area_code <> '13100')
        OR (area_level = 'ward' AND area_code LIKE '131%'))
GROUP BY area_code, area_name
ORDER BY rental_pct DESC
LIMIT 10;
```

## 計と内訳が同じ列に並ぶ

4つの軸とも、総数（コード 0）と内訳が同じ列にあります。集計するときは使わない軸を総数（0）に固定します。
固定しないと、総数と内訳を足して二重に数えます。

## 政令指定都市と東京23区は全体と区の両方がある

area_level = 'municipality' は政令指定都市を市全体で、東京の23区を特別区部（13100）の1行で持ちます。area_level = 'ward' は政令指定都市の区と特別区です。両方を足すと二重に数えます。

## 標本調査の誤差

住宅・土地統計調査は標本調査で、小さい地域ほど推定値の誤差が大きくなります。市区町村の空き家数の差や順位は、
総務省統計局が公表する標準誤差率の表で誤差を確かめてから論じてください。

出典: 総務省統計局 令和5年住宅・土地統計調査。
https://www.e-stat.go.jp/stat-search/database?statdisp_id=0004021631

## 補足: housing_survey.vacant_homes_by_city

令和5年住宅・土地統計調査の、全国・都道府県・市区町村別の空き家数を、空き家の種類（4区分）・腐朽・破損の有無・住宅の建て方・建物の構造で分けた表。
縦持ちで、1地域 = 空き家の種類5区分 × 腐朽破損3区分 × 建て方3区分 × 構造3区分（総数を含む、最大135行）。
2023年10月1日現在。
住宅・土地統計調査は標本調査で、値は推定値（10戸単位に丸めてある）。
都道府県の全域を覆うのは都道府県の行だけで、市区町村の行を足しても都道府県の値にはならない。
area_level が municipality の行と ward の行を両方足すと二重に数える。
原典の「-」（該当する数字が無い、または得られない）は vacant_homes が NULL になる。

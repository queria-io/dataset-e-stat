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

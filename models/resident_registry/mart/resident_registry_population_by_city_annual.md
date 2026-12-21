# 住民基本台帳 人口・世帯数・人口動態

全国・都道府県・市区町村ごとの人口・世帯数と、その1年間の出生・死亡・転入・転出です。
国勢調査が5年に1度なのに対しこちらは毎年で、1968年から2026年まで途切れなく続きます。

| テーブル | 内容 | 主なカラム |
|---------|------|-----------|
| population_by_city_annual | 住民基本台帳に基づく人口・世帯数・人口動態（年次） | reference_date / resident_kind / area_level / area_code / population_total / households / births / deaths / moved_in_total / moved_out_total |
| population_by_age_and_city_annual | 住民基本台帳に基づく男女別・5歳階級別人口（年次、1995年以降） | reference_date / resident_kind / area_level / area_code / sex / age_from / age_to / population |

## 調査期日と動態の対象期間

`reference_date` は2014年以降が1月1日、2013年以前が3月31日です。人口動態はその期日の
直前1年間で、1月1日基準の年は前年1月1日から12月31日、3月31日基準の年は前年度4月1日から
当年3月31日にあたります。基準日の切り替えをまたぐ2013年と2014年の間だけ、動態の対象
期間が3か月重なります。

1979年以前は人口と世帯数だけで、出生・死亡・転入・転出は NULL です。転入・転出の
国内／国外の内訳が付くのは2013年以降です。

## 住民区分

`resident_kind` は総計（total）・日本人住民（japanese）・外国人住民（foreign）が同じ列に
縦に積まれています。絞らずに合計すると二重に数えます。

3区分に分かれるのは2013年以降です。2012年以前は住民基本台帳が日本人住民のみを対象と
していたため japanese だけになります（外国人住民は2012年7月の法改正で対象になりました）。
日本人住民の系列だけが1968年から連続します。

```sql
-- 全国人口の年次推移（日本人住民、1968年から連続）
SELECT year, population_total
FROM population_by_city_annual
WHERE area_level = 'national' AND resident_kind = 'japanese'
ORDER BY year;
```

## 地域の粒度

`area_level` は national（全国計）・prefecture（都道府県）・municipality（市区町村）です。
municipality の行には郡・政令指定都市の合計・その行政区も含まれるので、絞らずに合計すると
政令市とその区、郡とその町村を二重に数えます。日本全域をちょうど1回覆う集計には
`area_code` で soumu.code.municipalities を引き、`is_municipality` で絞ります。

```sql
-- 2026年1月1日時点で人口の多い市区町村（政令市は1団体、行政区は数えない）
SELECT p.prefecture, p.city_and_county, p.population_total
FROM population_by_city_annual p
JOIN municipality m ON m.area_code = p.area_code
WHERE p.year = 2026 AND p.resident_kind = 'total'
  AND p.area_level = 'municipality' AND m.is_municipality
ORDER BY p.population_total DESC
LIMIT 10;
```

`area_code` は `local_government_code`（全国地方公共団体コード・6桁）の先頭5桁で、census / boundary /
soumu.code.municipalities と同じ標準地域コードです。東京都の島しょ集計行と2009年の北方領土6村は
元データが団体コードを持たないため、`local_government_code` と `area_code` が NULL になります。

合併で消滅したコードは現行の soumu.code.municipalities に無いため、古い年ほど結合できない行が
増えます（2026年は2,226行すべてが結合でき、1995年は3,881行のうち1,857行）。この結合で
絞った合計が全国計とちょうど一致するのは2019年以降で、それより前は消滅したコードの分だけ
少なくなります。合併をまたいで接続するには code.municipality_changes を使いますが、機械可読な
履歴は2007年4月2日以降のみです。

`social_change`（社会増減数）は増減数から自然増減数を引いた値で、転入転出だけでなく
職権記載・職権消除・帰化・国籍喪失といったその他の増減も含みます。
`moved_in_total - moved_out_total` とは一致しません。

## 年齢階級別人口

`population_by_age_and_city_annual` は同じ調査の年齢階級別人口で、1995年から年次で続きます。
地域・性別・年齢階級ごとに1行で、`resident_kind` と `area_level` の意味と注意は
population_by_city_annual と同じです。`sex` は total（男女計）・male・female が縦に積まれます。

年齢階級は5歳刻みで、`age_from` が下限、`age_to` が上限（その年齢を含む）です。最上位の
階級は2014年までが80歳以上、2015年からが100歳以上で、`age_to` は NULL です。2015年以降の
年齢構成を2014年以前と比べるときは、80歳以上を合算してそろえます。

```sql
-- 2026年1月1日時点の世田谷区の年齢階級別人口（総計・男女計）
SELECT age_from, age_to, population
FROM population_by_age_and_city_annual
WHERE year = 2026 AND resident_kind = 'total' AND sex = 'total'
  AND local_government_code = '131121'
ORDER BY age_from;
```

年齢階級の合計は population_by_city_annual の人口と一致しないことがあります。年齢不詳の住民は
人口にだけ入ります。外国人住民は、男が1〜9人・女が1〜9人・男女計が49人以下のいずれかに
当たる市区町村の年齢階級別の値が非公表で、`population` が NULL になります。その市区町村を
含む都道府県・郡・政令市の行と、その市区町村の総計（total）の区分の行は非公表分を含みません。
全国の行は非公表分を含むので、外国人住民と総計の区分では都道府県の行の合計が全国の行と
一致しません（2026年の外国人住民で6,215人の差）。

出典: 総務省 住民基本台帳に基づく人口、人口動態及び世帯数。
https://www.soumu.go.jp/main_sosiki/jichi_gyousei/daityo/jinkou_jinkoudoutai-setaisuu.html

## 補足: resident_registry.population_by_city_annual

総計 = 日本人住民 + 外国人住民 は全行で成り立つ。

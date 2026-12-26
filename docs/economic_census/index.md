# 経済センサス 産業大分類別の事業所数・従業者数・売上金額

| テーブル | 内容 | 主なカラム |
|---------|------|-----------|
| establishments_by_industry_and_city | 全国・都道府県・市区町村別、産業大分類別・経営組織別の民営事業所数・従業者数・売上（収入）金額 | area_code / industry_code / organization_code / establishments / employees / sales_million_yen |
| establishments_by_industry_and_city_2024 | 全国・都道府県・市区町村別、産業大分類別・経営組織別の民営事業所数・従業者数・売上（収入）金額（令和6年経済センサス‐基礎調査の参考表） | area_code / industry_code / organization_code / establishments / employees / sales_million_yen |
| establishments_by_industry_middle_and_city | 全国・都道府県・市区町村別、産業中分類別の民営事業所数・従業者数 | area_code / industry_code / industry_level / establishments / employees |
| establishments_by_industry_and_small_area | 町丁・大字別、産業大分類別の事業所数・従業者数（公務を含む） | area_code / city_code / town_name / industry_code / organization_code / establishments / employees |
| establishments_by_industry_and_mesh_1km | 1kmメッシュ別、産業大分類別の事業所数・従業者数（平成28年経済センサス・縦持ち） | mesh_code / mesh1_code / item_code / category / value |
| retail_establishments_by_city | 全国・都道府県・市区町村別、小売業の産業中分類別の事業所数・従業者数・年間商品販売額・売場面積 | area_code / industry_code / establishments / employees / sales_million_yen / floor_area_m2 |
| establishments_by_shopping_district | 商業集積地区（商店街）別、小売業・飲食サービス業・生活関連サービス業の事業所数・従業者数・売上（収入）金額・売場面積 | district_code / district_name / district_level / area_code / district_type_code / industry_code / establishments / employees / sales_million_yen / floor_area_m2 |

令和3年経済センサス‐活動調査（2021年6月1日現在）の産業横断的集計「売上（収入）金額等」
第2-1表です。国勢調査の employed_persons_by_industry_and_small_area が常住地ベース（住民がどの産業で働くか）
なのに対し、こちらは従業地ベース（事業所がどの産業か）です。

事業所数の母数がほかの表と違います。全国・全産業の事業所数は 4,870,898 で、事業所に関する
集計の民営事業所数 5,156,063 とは一致しません。売上（収入）金額等の集計は必要な事項の数値が
得られた事業所だけを対象にするためで、ほかの統計表の事業所数と突き合わせる用途には
使えません。

## 総数と内訳

総数と内訳が同じ列に縦に並ぶ軸が3つあります。絞らずに合計すると何重にも数えます。

産業（industry_code）の深さは industry_level に出ています。重複なく全産業を覆うのは
AB（農林漁業）と industry_level = 2 の16区分を合わせた17区分で、その和が AR（全産業）に
一致します。

経営組織（organization_code）は 0（総数）= 1（個人）+ 2（会社）+ 3（会社以外の法人）です。
S1・S2 は内数の別掲なので is_reprint で落とします。

地域（area_code）は area_level で判別します。

| area_level | 内容 | 地域数 | 事業所数の合計 |
|-----------|------|-------:|--------------:|
| national | 全国 | 1 | 4,870,898 |
| prefecture | 都道府県 | 47 | 4,870,898 |
| municipality | 市・町村・特別区部 | 1,719 | 4,870,898 |
| ward | 政令指定都市の行政区・特別区・境界未定地域 | 199 | 1,537,160 |

特別区は ward に入り、その親「特別区部」（13100）が municipality に立ちます。特別区部には
23区のほかに境界未定地域（13199）も含まれます。

```sql
-- 全国の産業別 事業所数・従業者数（重複なく数える17区分）
SELECT industry_code, industry_name, establishments, employees
FROM e_stat.economic_census.establishments_by_industry_and_city
WHERE area_code = '00000' AND organization_code = '0'
  AND (industry_code = 'AB' OR industry_level = 2)
ORDER BY establishments DESC;
```

## 売上（収入）金額が無い産業

売上（収入）金額は産業によって調査されておらず、建設業・電気ガス熱供給水道業・
情報通信業・運輸業郵便業・金融業保険業・教育学習支援業・複合サービス事業・
サービス業（他に分類されないもの）は NULL です。内訳の一部が欠けるため、全産業（AR）と
非農林漁業（CR）の売上も NULL になります。事業所数と従業者数は全産業で揃っています。

原典が区分ごとに丸めているため、売上（収入）金額は内訳の和が総数と最大1百万円ずれる
産業があります。

1事業所当たり売上（収入）金額と従業者1人当たり売上（収入）金額は、この表の事業所数・
従業者数で割り直した値とは一致しません（原典の分母が違い、両方が揃う約6.1万行のうち
一致するのは1.4万行未満です）。1事業所当たり従業者数は従業者数÷事業所数に一致します。

```sql
-- 市区町村別 卸売業，小売業の従業者1人当たり売上（万円）
SELECT area_name, employees, sales_per_employee_10k_yen
FROM e_stat.economic_census.establishments_by_industry_and_city
WHERE industry_code = 'I' AND organization_code = '0'
  AND area_level = 'municipality' AND employees >= 10000
ORDER BY sales_per_employee_10k_yen DESC
LIMIT 10;
```

原典が「-」（該当数字なし）・「･･･」（調査していないもの）・「X」（秘匿）の区分は NULL に
なり、3つの意味は区別できません。

出典: 総務省・経済産業省 令和3年経済センサス‐活動調査 事業所に関する集計
産業横断的集計 売上（収入）金額等（第2-1表）。https://www.e-stat.go.jp/

## 令和6年の表（establishments_by_industry_and_city_2024）

令和6年経済センサス‐基礎調査（2024年6月1日現在）の甲調査 参考表 第3表です。令和6年の調査は、雇用者のいない
個人経営の事業所を調べていません。参考表は、その分に令和3年経済センサス‐活動調査の値を足しています。

全国・全産業の民営事業所数は 4,758,114、従業者数は 56,518,536 です。経営組織の総数は、外国の会社（S1、
1,333 事業所）と法人でない団体（S2、22,690 事業所）を含みません。2つを足すと 4,782,137 事業所です。
産業分類は日本標準産業分類の第14回改定で、令和3年の表（第13回改定）と区分が少し違います。

```sql
-- 市区町村別 産業大分類別の民営の従業者数（重複なく数える17区分）
SELECT area_code, area_name, industry_name, SUM(employees) AS employees
FROM e_stat.economic_census.establishments_by_industry_and_city_2024
WHERE area_level = 'municipality' AND organization_code IN ('0', 'S1', 'S2')
  AND (industry_code = 'AB' OR industry_level = 2)
GROUP BY ALL;
```

出典: 総務省・経済産業省 令和6年経済センサス‐基礎調査 甲調査 参考表 第3表。
https://www.e-stat.go.jp/stat-search/files?stat_infid=000040389374

## 産業中分類別の表（establishments_by_industry_middle_and_city）

事業所に関する集計 産業横断的集計「事業所数、従業者数」第6-1表の、民営事業所数と従業者数（男女計）を
産業中分類まで持つ表です。宿泊業（75）・飲食店（76）・持ち帰り・配達飲食サービス業（77）のように、
大分類より細かい区分で地域を比べられます。1地域につき産業130区分の130行で、地域の段（area_level）は
establishments_by_industry_and_city と同じです。

全国・全産業の事業所数は 5,156,063、従業者数は 57,949,915 です。establishments_by_industry_and_city（売上（収入）
金額等の集計）とは母数が違うので、2つの表の事業所数は一致しません。

産業の深さは industry_level に出ています。1 が全産業（AR）・農林漁業（AB）・非農林漁業（CR）、2 が大分類、
3 が大分類の内訳（M1 宿泊業・M2 飲食店，持ち帰り・配達飲食サービス業 など）、4 が中分類です。
AR = AB + CR、CR = 大分類の和、大分類 = 内訳の和は全行で成り立ちます。重複なく全産業を覆うのは
AB と C〜R の17区分です。A（農業，林業）+ B（漁業）は AB より小さいことがあるので、industry_level = 2 を
そのまま足しても AR に一致しません。中分類の和は親と一致せず、
親より小さいことがあります（全国の全産業で 1,190 事業所少ない）。

原典の「-」（該当数字なし）は 0 で入ります。この表には秘匿（X）がありません。

```sql
-- 都道府県別 宿泊業・飲食店・持ち帰り・配達飲食サービス業の事業所数
SELECT area_code, area_name, industry_code, industry_name, establishments, employees
FROM e_stat.economic_census.establishments_by_industry_middle_and_city
WHERE area_level = 'prefecture' AND industry_code IN ('75', '76', '77')
ORDER BY area_code, industry_code;
```

出典: 総務省・経済産業省 令和3年経済センサス‐活動調査 事業所に関する集計
産業横断的集計 事業所数、従業者数（第6-1表）。https://www.e-stat.go.jp/statistics/00200553

## 町丁・大字別の表（establishments_by_industry_and_small_area）

事業所に関する集計 産業横断的集計「事業所数、従業者数（町丁・大字別結果）」第31表です。市区町村と町丁・大字ごとの
事業所数と従業者数を、産業大分類別に持ちます。総数（organization_code = 0）は公務（S）の事業所を含みます。

町丁・大字の合計は、事業所数 5,288,891・従業者数 62,427,908 です。民営（organization_code = 1）は 5,156,063 と
57,949,915 で、産業中分類別の表の全国の値に一致します。市区町村の行の合計は 5,289,349 と 62,440,533 で、
町丁・大字の行が無い地域の分だけ多くなります。該当の事業所が無い地域と産業の組は、行がありません。

町丁・大字の区切りとコードは国勢調査の小地域と違います。つなぐときは市区町村コードと町丁・大字名を使います。

```sql
-- 千代田区で従業者の多い町丁・大字
SELECT town_name, establishments, employees
FROM e_stat.economic_census.establishments_by_industry_and_small_area
WHERE city_code = '13101' AND area_level = 'small_area'
  AND industry_code = 'AS' AND organization_code = '0'
ORDER BY employees DESC
LIMIT 10;
```

出典: 総務省・経済産業省 令和3年経済センサス‐活動調査 事業所に関する集計
産業横断的集計 事業所数、従業者数（町丁・大字別結果）第31表。https://www.e-stat.go.jp/statistics/00200553

## 小売業の市区町村別の表（retail_establishments_by_city）

establishments_by_industry_and_city は卸売業と小売業が1つの大分類（I）にまとまっています。小売業だけの
年間商品販売額と売場面積は、卸売業，小売業に関する集計 産業編（市区町村表）の
retail_establishments_by_city にあります。1地域につき小売業計（I2）と中分類6区分（56 各種商品・
57 織物衣服身の回り品・58 飲食料品・59 機械器具・60 その他・61 無店舗）の7行で、
地域の段（area_level）は establishments_by_industry_and_city と同じです。

この集計は管理，補助的経済活動のみを行う事業所・格付不能の事業所などを除くので、全国の
小売業計は事業所数 755,015・年間商品販売額 133兆2,575億円です。同じ調査の総括表
（事業所数 880,031・年間商品販売額 138兆1,804億円）より小さく、売場面積は一致します。

事業所数と従業者数は秘匿が無く、市町村の和が都道府県・全国に一致します。年間商品販売額と
売場面積は事業所が少ない区分が秘匿されて NULL になります（小売業計の年間商品販売額が NULL の
市町村は1,719のうち105）。事業所が無い区分は 0 です。

```sql
-- 市区町村別 飲食料品小売業の年間商品販売額（全域を覆い、重複しない）
SELECT area_code, area_name, establishments, sales_million_yen, floor_area_m2
FROM e_stat.economic_census.retail_establishments_by_city
WHERE area_level = 'municipality' AND industry_code = '58'
ORDER BY sales_million_yen DESC NULLS LAST
LIMIT 10;
```

この表は毎日の更新（CI）では e-Stat から取らず、手元で1回だけ取り込んでいます
（下の「手元で1回だけ取り込む統計表」）。

出典: 総務省・経済産業省 令和3年経済センサス‐活動調査 卸売業，小売業に関する集計
産業編（市区町村表）第1表・第2表。https://www.e-stat.go.jp/statistics/00200553

## 商業集積地区（商店街）別の表（establishments_by_shopping_district）

立地環境特性編の、商業集積地区（商店街）12,535地区ごとの表です。商業集積地区は、小売業・飲食店・
サービス業の事業所が近接して30店舗以上集まる商店街を概ね1つずつ区切った地区で、駅ビルや
ショッピングセンターも原則1地区になります。1地区につき小売業計（I2）・飲食サービス業計（M2）・
生活関連サービス業計（N）の3行で、地区の行（district_level = 'district'）のほかに、全国・都道府県・
市区町村・区ごとの計の行があります。地区のある市区町村は1,334です。

地区の位置（座標・境界・町丁目）は原典にありません。地区は名前（銀座地域、新宿駅西口など）と、
それが計上された市区町村（area_code）だけで特定します。同じ名前の地区が別の市区町村にもあります
（本町商店街は94地区）。

全国の地区の小売業は事業所数 259,039・売上（収入）金額 49兆8,238億円・売場面積 54,794,283m2 です。
小売業の金額は年間商品販売額ではなく売上（収入）金額で、従業者数は臨時雇用者を含むので、
retail_establishments_by_city の値とは比べられません。

事業所数・大規模小売店舗内事業所数・従業者数は秘匿が無く、地区の和が市区町村の計に一致します。
売上（収入）金額と売場面積は秘匿の地区が NULL になります（事業所のある地区のうち、小売業で4.9%、
飲食サービス業で19.8%、生活関連サービス業で23.5%）。売場面積は、事業所があっても「-」（該当数字なし）の
地区も NULL になります。市区町村の計はほとんど秘匿されないので、
市区町村ごとに比べるときは計の行を使います。

```sql
-- 小売業の売上（収入）金額が大きい商業集積地区
SELECT district_code, district_name, area_code, district_type,
       establishments, sales_million_yen, floor_area_m2
FROM e_stat.economic_census.establishments_by_shopping_district
WHERE district_level = 'district' AND industry_code = 'I2'
ORDER BY sales_million_yen DESC NULLS LAST
LIMIT 10;
```

この表は毎日の更新（CI）では e-Stat から取らず、手元で1回だけ取り込んでいます
（下の「手元で1回だけ取り込む統計表」）。

出典: 総務省・経済産業省 令和3年経済センサス‐活動調査 立地環境特性編
商業集積地区（商店街）別の表。https://www.e-stat.go.jp/statistics/00200553

## 補足: economic_census.establishments_by_industry_and_city

1地域につき 産業27区分 × 経営組織6区分 = 162行の縦持ちで、地域は1,966。
事業所数をほかの統計表と突き合わせる用途には使えない。
売上が入るのは農林漁業・鉱業・製造業・卸売業小売業・不動産業物品賃貸業・学術研究専門技術サービス業・宿泊業飲食サービス業・生活関連サービス業娯楽業・医療福祉と、G2・O2・Q2・R2 の内訳。
産業は industry_level = 2 の16区分に AB（農林漁業）を足した17区分が重複のない全産業で、その和が AR に一致する。
経営組織は organization_code = '0'（総数）が個人・会社・会社以外の法人の和で、is_reprint が真の2区分は内数の別掲。
特別区は 'ward' に入り、その親「特別区部」（13100）が'municipality' に立つ。
中央値で約3.4%大きい）。

## 補足: economic_census.establishments_by_industry_and_mesh_1km

平成28年経済センサス‐活動調査の地域メッシュ統計のうち、1kmメッシュ（3次メッシュ）別の産業大分類別の事業所数と従業者数を縦持ちで収録する。
事業所の所在地で数えるので、どこで人が働いているか（従業地ベース）の分布になる。
item_code に産業と「事業所数／従業者数」の別が入る。
0010 が全産業の事業所数、0200 が全産業の従業者数で、全産業は A～R（S 公務を除く）。
経済センサスのメッシュ統計は、e-Stat の API には平成28年までしか登録されていない。

## 補足: economic_census.retail_establishments_by_city

2021年6月1日現在、年間商品販売額は2020年1年間。
1地域につき 小売業計と中分類6区分（各種商品・織物衣服身の回り品・飲食料品・機械器具・その他・無店舗）の7行で、地域は1,966。
集計対象がほかの表と違う。
この表は小売業に格付された事業所のうち、管理，補助的経済活動のみを行う事業所、産業分類が格付不能の事業所、商品販売額と仲立手数料のいずれも無い法人の事業所を除いて集計している。
全国の小売業計は事業所数 755,015・従業者数 6,464,650・年間商品販売額 133兆2,575億円で、同じ調査の総括表（全事業所を対象にした事業所数 880,031・年間商品販売額 138兆1,804億円）より小さい。
売場面積（136,952,597m2）は総括表と一致する。
産業は industry_code = 'I2'（小売業計）が industry_level = 2 の中分類6区分の和。
特別区は 'ward' に入り、その親「特別区部」（13100）が'municipality' に立つ。
政令指定都市も 'municipality' に市の行があり、その区が 'ward' に入る。
事業所数と従業者数は原典に秘匿が無く、該当数字なし（「-」）は 0 で入る。
都道府県・全国の値は市町村の和に一致する。
町村の表は、事業所があっても年間商品販売額を「-」とするものがあり（小売業計で14町村）、これも NULL で入る。
無店舗小売業は売場を持たないので売場面積が常に NULL。
年間商品販売額は原典が区分ごとに丸めているため、内訳の和が総数と最大5百万円ずれる。
原典は市・区の表（産業小分類別）と町村の表（産業中分類別）の2つに分かれている。
市・特別区部・区は前者、町村は後者から取り、産業は中分類の粒度にそろえている。

## 補足: economic_census.establishments_by_shopping_district

2021年6月1日現在、売上（収入）金額は2020年1年間。
地区のほかに、全国・都道府県・市区町村・区ごとの商業集積地区の計の行もある。
商業集積地区は商店街を形成している地区で、概ね1つの商店街（小売業・飲食店・サービス業の事業所が近接して30店舗以上集積しているもの）を1地区とする。
ショッピングセンターや駅ビルも原則として1地区になる。
district_type_code は立地環境特性の細分類（11 駅周辺型・12 市街地型・13 住宅地背景型・14 ロードサイド型・15 その他）。
地区は名前（銀座地域・新宿駅西口・本町商店街など）と、それが計上された市区町村（area_code）でしか特定できない。
同じ名前の地区がほかの市区町村にもある（本町商店街は94地区）ので、名前で結合するときは area_code もそろえる。
市区町村を跨ぐ地区も、どれか1つの市区町村に計上されている。
全国の地区の計は、小売業が事業所数 259,039・従業者数 2,316,334・売上（収入）金額 49兆8,238億円・売場面積 54,794,283m2、飲食サービス業が事業所数 188,254・売上（収入）金額 5兆7,371億円、生活関連サービス業が事業所数 93,803・売上（収入）金額2兆5,367億円。
立地環境特性編の小売業全体（事業所数 755,015・売上（収入）金額 146兆5,317億円）のうち、商業集積地区にある分を表す。
district_level が'district' の行だけ、または 'municipality' の行だけを足すと全国の計に一致する（事業所数・従業者数）。
'ward' は政令指定都市と特別区部の内訳で、その地区は区の下に入る。
商業集積地区が1つも無い市区町村は行が無い（地区のある市区町村は1,334）。
子の和は親の計に一致する。
売上（収入）金額と売場面積は、集計対象の事業所が1か2の地区と、差し引きでそれが分かる地区が秘匿（「x」）されて NULL になる。
事業所のある地区のうち売上が NULL なのは、小売業 605/12,473（4.9%）・飲食サービス業 2,357/11,875（19.8%）・生活関連サービス業 2,787/11,840（23.5%）。
小売業の売場面積が NULL の地区は 996。
売場面積は事業所があっても「-」（該当数字なし）の地区があり、これも秘匿と区別できずに NULL で入る（996 のうち少なくとも 444 は、計から分かっている地区を引くと 0 になる）。
市区町村の計は秘匿がほとんど無いので、市区町村ごとに比べるときは計の行を使う。
売上（収入）金額は原典が地区ごとに丸めているため、地区の和が計と最大で（地区数 + 1）× 0.5 百万円ずれる。

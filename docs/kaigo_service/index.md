# 介護サービス施設・事業所調査（insurance_facilities_by_city_annual）

介護老人福祉施設（特別養護老人ホーム）・介護老人保健施設・介護医療院・介護療養型医療施設の施設数と定員を、市区町村別・施設の種類別に収録します。テーブルは `e_stat.long_term_care_services.insurance_facilities_by_city_annual`。2001年から2024年までの534,444行で、調査日は毎年10月1日です。

出典: [厚生労働省 介護サービス施設・事業所調査](https://www.e-stat.go.jp/stat-search/files?toukei=00450042)

## 列の使い方

1セル1行の縦持ちです。指標を `measure` で選び、地域と施設の種類で絞ります。

## 市区町村で並べる

```sql
SELECT area_name, prefecture_name, value AS capacity
FROM e_stat.long_term_care_services.insurance_facilities_by_city_annual
WHERE survey_year = 2024
  AND facility_type = '介護老人福祉施設'
  AND measure = 'capacity'
  AND area_kind IN ('municipality', 'designated_city')
ORDER BY value DESC
LIMIT 10
```

2024年の介護老人福祉施設の定員は横浜市が18,037人で最も多く、大阪市13,715人、名古屋市8,439人と続きます。全国1,741市区町村のうち、介護保険施設が1つも無いのは86です。

## 行政区の行を足すと二重に数える

政令指定都市は市の合計行（`designated_city`）と行政区の行（`ward`）が両方並びます。足し合わせて全国になるのは `municipality` と `designated_city` だけです。

```sql
-- 市区町村を足すと全国の行と一致する
SELECT
    SUM(value) FILTER (WHERE area_kind = 'nationwide') AS nationwide,
    SUM(value) FILTER (WHERE area_kind IN ('municipality', 'designated_city')) AS summed,
    SUM(value) FILTER (WHERE area_kind IN ('municipality', 'designated_city', 'ward')) AS with_wards
FROM e_stat.long_term_care_services.insurance_facilities_by_city_annual
WHERE survey_year = 2024
  AND facility_type = '介護老人福祉施設'
  AND measure = 'capacity'
```

2024年の介護老人福祉施設の定員は、全国の行も市区町村の合計も604,469人です。行政区を混ぜると724,785人になります。

東京23区は基礎自治体なので `municipality` です。同じ「区」でも政令指定都市の行政区とは扱いが逆になります。2004年〜2010年調査にはその集計行「特別区」（13100）が並び、これは `district` です。

## 基本票と詳細票で母集団が違う

2012年調査から、全施設を数える基本票と、回収率の変動を受ける詳細票の2本立てになりました。2017年調査までは両方があり、2018年調査からは基本票だけです。`survey_form` を指定しないと1つの地域・施設に2行返ります。

```sql
-- 全国の定員の推移。基本票にそろえる
SELECT survey_year, facility_type, value AS capacity
FROM e_stat.long_term_care_services.insurance_facilities_by_city_annual
WHERE area_kind = 'nationwide'
  AND measure = 'capacity'
  AND survey_form = '基本票'
ORDER BY survey_year, facility_type
```

基本票でそろえると、介護老人福祉施設の定員は2012年の475,695人から2024年の604,469人へ増え、介護老人保健施設は352,182人から365,939人とほぼ横ばいです。

票をまたぐと実体のない段差が出ます。介護老人福祉施設の施設数は2017年調査が詳細票7,299・基本票7,891で、詳細票から2018年調査の基本票8,097につなぐと1割の跳ねになります。

2011年調査までは票が1種類しか無いので `survey_form` は NULL です。原典は2010年・2011年調査と2012年〜2017年調査の詳細票に「調査方法の変更等による回収率変動の影響を受けているため、数量を示す施設数等の実数は前年以前と単純に年次比較できない」と注記しています。

## 施設の種類は年で入れ替わる

介護医療院は2018年調査から表に出ます（62施設 → 2024年調査で917施設）。入れ替わりに介護療養型医療施設が減り（2012年調査1,759施設 → 2023年調査197施設）、2024年調査では表から無くなります。

介護療養型医療施設の定員は原典の見出しが「病床数」ですが、数えているものは同じ枠の数なので `measure = 'capacity'` に寄せてあります。

## 地域コードは調査時点のもの

`area_code` は調査した年の標準地域コードです。平成の大合併で消えたコードも入っているので、2001年〜2024年調査に出る3,785コードのうち、現行の `soumu.code.municipalities` に残るのは1,960です。

```sql
-- 現行の市区町村だけに絞る
SELECT f.area_name, f.value
FROM e_stat.long_term_care_services.insurance_facilities_by_city_annual f
JOIN soumu.code.municipalities m ON m.area_code = f.area_code
WHERE f.survey_year = 2024
  AND f.facility_type = '介護老人保健施設'
  AND f.measure = 'capacity'
  AND m.is_municipality
ORDER BY f.value DESC
LIMIT 10
```

年をまたいで同じ市区町村を追うときは `code.municipality_changes` で新旧のコードをつなぎます。収録は2007年4月2日以降の変更だけなので、平成の大合併のピーク（1999年〜2006年）はつながりません。

全国の行があるのは2004年調査からです。2001年〜2003年調査は都道府県から始まります。

## 常勤換算従事者数は2017年調査まで

`measure = 'fte_workers'` が入るのは2017年調査までで、2018年調査からは表にありません。原典が1の位で丸めた値なので、市区町村を足し上げても上位の行と一致しません（全国との最大差は市区町村の合計で118人、都道府県の合計で7人）。

## この調査に入っていない施設

保育所・障害者支援施設・児童養護施設・養護老人ホームなどは、この調査ではなく社会福祉施設等調査の対象です。[社会福祉施設の施設数・定員・従事者数](../../models/welfare_facility/mart/welfare_facility_facilities_by_type_and_prefecture_annual.fdl.md)を参照してください。

訪問介護・通所介護などの居宅サービス事業所と地域密着型サービスの事業所数は、下の `service_establishments_by_prefecture_annual` にあります。

事業所1件ごとの名簿が必要なときは mhlw データセットの `long_term_care.establishments` を参照してください。あちらは現時点の一覧で、年次の増減はこの表でしか追えません。

## 値が NULL の行

その年その市区町村にその種類の施設が無い行は NULL です。値が入るのは年・指標ごとに51.7%〜72.3%の行なので、集計の前に `value IS NOT NULL` で絞るか、`SUM` の NULL 無視に任せます。

## 居宅サービス・地域密着型サービスの事業所数（service_establishments_by_prefecture_annual）

訪問介護・通所介護・訪問看護ステーション・居宅介護支援・認知症対応型共同生活介護（グループホーム）などの事業所数を、都道府県別・サービスの種類別に収録します。テーブルは `e_stat.long_term_care_services.service_establishments_by_prefecture_annual`。基本票の4表（居宅サービス・介護予防サービス・地域密着型サービス・地域密着型介護予防サービス）を1つにしたもので、2013年から2024年までの46,087行です。

- survey_year: 調査年
- area_code / area_name / area_kind: 標準地域コード / 地域名 / 集計の段（`nationwide` / `prefecture` / `designated_city` / `core_city`）
- prefecture_code / prefecture_name: 都道府県コード / 都道府県名
- service_category: サービスの区分（原典の表）
- service_type: サービスの種類
- value: 事業所数

```sql
SELECT area_name, value AS establishments
FROM e_stat.long_term_care_services.service_establishments_by_prefecture_annual
WHERE survey_year = 2024
  AND area_kind = 'prefecture'
  AND service_type = '訪問介護'
ORDER BY value DESC
LIMIT 10
```

2024年の訪問介護は大阪府が5,811で最も多く、東京都3,265、神奈川県2,258、愛知県2,004と続きます。

### 指定都市・中核市は再掲

行は全国・47都道府県と、その再掲の指定都市・中核市までで、市区町村の粒度はありません。足し合わせて全国になるのは `area_kind = 'prefecture'` の行だけです。指定都市と中核市は都道府県の内数なので、混ぜると二重に数えます。中核市は年とともに増えます（2013年調査42市 → 2024年調査62市）。

原典の行見出しは地域名だけなので、`area_code` は `soumu.code.municipalities` の現行の名前から当てています。

### 通所介護は2016年に半分が地域密着型へ移る

2016年4月に定員18人以下の通所介護が地域密着型通所介護へ移りました。通所介護は2015年調査43,406から2016年調査23,038へ半減し、地域密着型通所介護が2016年調査21,063で現れます。年をまたいで比べるときは2つを合わせます。

```sql
SELECT survey_year,
    SUM(value) FILTER (WHERE service_type = '通所介護') AS day_service,
    SUM(value) FILTER (WHERE service_type = '地域密着型通所介護') AS community_day_service
FROM e_stat.long_term_care_services.service_establishments_by_prefecture_annual
WHERE area_kind = 'nationwide'
GROUP BY survey_year
ORDER BY survey_year
```

介護予防訪問介護と介護予防通所介護は総合事業へ移り、2017年調査を最後に表から無くなります。原典が「-」（該当なし）のセルは NULL です。

## 補足: 介護サービス施設・事業所調査 介護保険施設数・定員・事業所数（kaigo_service スキーマ）

| テーブル | 内容 | 主なカラム |
|---------|------|-----------|
| insurance_facilities_by_city_annual | 市区町村別・施設の種類別の介護保険施設数・定員 | survey_year / area_code / area_name / area_kind / prefecture_code / prefecture_name / facility_type / survey_form / measure / value |
| service_establishments_by_prefecture_annual | 都道府県別・サービスの種類別の居宅サービス・地域密着型サービスの事業所数 | survey_year / area_code / area_name / area_kind / prefecture_code / prefecture_name / service_category / service_type / value |

1セル1行の縦持ちで、指標は `measure` で選びます（`facility_count` 施設数、`capacity` 定員、
`fte_workers` 常勤換算従事者数）。常勤換算従事者数が入るのは2017年調査までです。値が入るのは
年・指標ごとに51.7%〜72.3%の行で、残りはその年その市区町村にその種類の施設が無い行です。

#### 行政区の行を足すと二重に数える

政令指定都市は市の合計行とその行政区の行が両方並びます。足し合わせて全国になるのは
`area_kind` が `municipality` と `designated_city` の行だけです。行政区（`ward`）を混ぜると
2024年の介護老人福祉施設の定員が全国604,469人に対して724,785人になります。

## 補足: long_term_care_services.insurance_facilities_by_city_annual

介護サービス施設・事業所調査の介護保険施設数・定員を、市区町村別・施設の種類別に1セル1行で収録する。
これらの施設は社会福祉施設等調査（welfare_facility.facilities_by_type_and_prefecture_annual）には1行も入らない。
収録は2001年〜2024年調査の24年、534,444行。
地域は市区町村まで下りる。
全国・47都道府県・市区町村に加えて、政令指定都市の行政区の行がある。
area_code は調査時点の標準地域コードなので、平成の大合併の前後で同じ市区町村が別のコードで並ぶ。
指標（measure）は施設数 facility_count・定員 capacity・常勤換算従事者数fte_workers の3つ。
2012年調査から基本票（全施設）と詳細票（回収率の変動を受ける）の2本立てになり、2017年調査まで両方が出る。
年をまたぐ系列はsurvey_form をそろえて作る。
介護医療院は2018年調査から表に出る（62施設・定員4,533人 → 2024年調査で917施設・定員52,837人）。
https://www.e-stat.go.jp/stat-search/files?toukei=00450042厚生労働省ポータル: https://www.mhlw.go.jp/toukei/list/24-22-2.html

## 補足: long_term_care_services.service_establishments_by_prefecture_annual

収録は2013年〜2024年調査の12年、46,087行。
サービスの種類は制度改正で入れ替わる。
年をまたいで比べるときは地域密着型通所介護（2016年調査21,063）と合わせる。
https://www.e-stat.go.jp/stat-search/files?toukei=00450042厚生労働省ポータル: https://www.mhlw.go.jp/toukei/list/24-22-2.html

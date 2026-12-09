# 介護保険事業状況報告 保険者別の第1号被保険者数・要介護認定者数

厚生労働省の介護保険事業状況報告（年報）から作った3表です。介護サービスの事業所を数える
kaigo_service とは別の統計で、こちらは保険者（介護保険を運営する市区町村や広域連合）ごとの
被保険者と認定者の人数です。どの年度も年度末（3月末）現在です。

| テーブル | 内容 |
|---------|------|
| insured_persons_by_insurer_annual | 第1号被保険者数（65歳以上）。保険者 × 年齢の区分・再掲（2001〜2024年度・224,121行） |
| certified_persons_by_insurer_annual | 要介護（要支援）認定者数（男女計）。保険者 × 被保険者の区分 × 年齢 × 要介護度（2001〜2024年度・2,230,160行） |
| union_municipalities | 広域連合・一部事務組合（39団体）と構成市町村（207）の対応（2024年度末） |

## 保険者と市区町村コード

保険者は市区町村と、複数の市町村でつくる広域連合・一部事務組合が混ざります
（`insurer_kind` が `municipality` / `union`、全国の行が `nationwide`）。原典に保険者番号は
無く、都道府県名と保険者名だけが並ぶので、市区町村が単独で保険者の行は現行の
`soumu.code.municipalities` に名前で当てた標準地域コード（5桁）を `area_code` に持ちます。
合併で無くなった市町村は当たらず NULL です（2001年度は1,476、2019年度以降は0）。

広域連合の値は構成市町村の合計で、市町村ごとの内訳は原典にありません。市町村の単位で
見るときは `union_municipalities` で広域連合を構成市町村に展開し、広域連合の値をそのまま付けます。
現行の市区町村（北方領土の6村を除く）は、単独の保険者か `union_municipalities` の広域連合の
どちらか1つにちょうど入ります。`union_municipalities` は2024年度の顔ぶれなので、過去の年度には
当てません。

都道府県の行はありません。保険者を足すと、2002年度以降は全国の行とすべての区分で一致します。

```sql
-- 2024年度の第1号被保険者の認定率（市区町村が単独で保険者の行）
SELECT c.area_code, c.insurer_name, c.value AS certified, i.value AS insured,
       c.value / i.value AS certification_rate
FROM e_stat.long_term_care_insurance.certified_persons_by_insurer_annual c
JOIN e_stat.long_term_care_insurance.insured_persons_by_insurer_annual i
  USING (fiscal_year, prefecture_code, insurer_name)
WHERE c.fiscal_year = 2024 AND c.insurer_kind = 'municipality'
  AND c.insured_category = '第1号被保険者' AND c.age_group IS NULL AND c.care_level = '合計'
  AND i.category = '計'
ORDER BY certification_rate DESC
LIMIT 10;
```

## 二重に数える軸と区分の変わり目

`certified_persons_by_insurer_annual` は被保険者の区分（総数 = 第1号 + 第2号）、第1号の年齢の内訳
（`age_group` が NULL の行が合計）、要介護度（「合計」が内訳の合計）の3つで二重に数えます。
`insured_persons_by_insurer_annual` の外国人被保険者・住所地特例被保険者は計の内数（再掲）です。

要介護度は2006年度に要支援が要支援1・2に分かれ、2009年度まで経過的要介護があります。
年齢の内訳は、認定者が2014年度から5歳刻み、被保険者が2018年度から85歳以上を分けます。
値は原典の「-」を0にしています。2013年度の長野県平谷村の要支援1に負の値が3セルあり、
そのまま持ちます。

この3表は毎日の更新（CI）では取らず、手元で1回だけ取り込んでいます
（下の「手元で1回だけ取り込む統計表」）。`union_municipalities` は seed（`seeds/long_term_care_insurance_union_members.csv`）で、
広域連合の顔ぶれが変わったら手で直します（`tests/long_term_care_insurance_union_members_is_exhaustive.sql` が
最新年度の保険者とずれると落ちます）。

出典: 厚生労働省 介護保険事業状況報告（年報）。https://www.e-stat.go.jp/stat-search/files?toukei=00450351

## 補足: long_term_care_insurance.certified_persons_by_insurer_annual

介護保険事業状況報告（年報）の要介護（要支援）認定者数を、保険者別・被保険者の区分別・要介護度別に1セル1行で収録する（男女計）。
2001年度〜2024年度の24年度、2,230,160行。
市区町村が単独で保険者の行は area_code（標準地域コード5桁）を持ち、広域連合・一部事務組合は long_term_care_insurance.union_municipalities で構成市町村に展開する。
認定率は insured_persons_by_insurer_annual の第1号被保険者数（category = '計'）で、第1号被保険者の合計を割る。
二重に数える軸が3つある。
- 被保険者の区分（insured_category）: 総数 = 第1号被保険者 + 第2号被保険者（40〜64歳）。
第1号被保険者は年齢の内訳（age_group）を持ち、age_group が NULL の行がその合計- 要介護度（care_level）: 「合計」が内訳の合計- 地域: 全国の行（insurer_kind = 'nationwide'）と保険者が同居する。
都道府県の行は無いどれも、内訳の合計は上位の行とすべての年度・保険者で一致する（2001年度は全国の行が無い）。
要介護度の区分は制度改正で変わる。
2005年度までは要支援・要介護1〜5、2006〜2009年度は要支援1・要支援2・経過的要介護・要介護1〜5、2010年度からは要支援1・要支援2・要介護1〜5。
年齢の内訳は2013年度まで 65歳以上75歳未満／75歳以上、2014年度から5歳刻み（65歳以上70歳未満〜90歳以上の6区分）。
負の値が3セルある（2013年度 長野県平谷村の要支援1）。
原典の注のとおり、受給者台帳の提出後に要介護度が遡って変わった分の差し引きで、そのまま持つ。

## 補足: long_term_care_insurance.insured_persons_by_insurer_annual

介護保険事業状況報告（年報）の第1号被保険者数（65歳以上の被保険者）を、保険者別・年齢の区分別に1セル1行で収録する。
2001年度〜2024年度の24年度、224,121行。
2024年度は1,573保険者のうち39が広域連合・一部事務組合で、その構成市町村は long_term_care_insurance.union_municipalities にある。
合併で無くなった市町村は当たらず NULL（2001年度は市区町村の保険者2,813のうち1,476、2005年度は110、2010年度は16、2019年度以降は0）。
6桁の全国地方公共団体コード（lg_code）とは別体系なので、つなぐときは桁と体系を揃える。
行は全国1行と保険者。
都道府県の行は無いので、都道府県の値は保険者を足して出す（保険者の合計は2002年度以降、全国の行とすべての区分で一致する）。
2001年度は全国の行が無く、公表を見合わせた2保険者が表に無い。
平成の大合併で保険者は2001年度の2,875から2010年度の1,587へ減る。
区分（category）は計・年齢の区分・再掲の3種が同じ列に並ぶ。
年齢の区分は2017年度まで「65歳以上75歳未満」「75歳以上」、2018年度から「65歳以上75歳未満」「75歳以上85歳未満」「85歳以上」。
外国人被保険者と住所地特例被保険者は計の内数（再掲）なので、足すと二重に数える。

## 補足: long_term_care_insurance.union_municipalities

介護保険の保険者のうち、複数の市町村でつくる広域連合・一部事務組合（39団体）と、それを構成する市町村（207）の対応。
2024年度末の時点。
原典（介護保険事業状況報告）には構成市町村が無いので、2024年度の保険者の一覧と現行の標準地域コードから起こした。
2023年度以前は広域連合の顔ぶれが違う（2001年度は62団体）ので、過去の年度には当てない。

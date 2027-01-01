---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: port.cargo_tonnage_by_port_annual
title:
  ja: 港別の海上出入貨物トン数（年次）
  en: Maritime cargo tonnage by port (annual)
description:
  ja: '港湾調査の甲種港湾の港別・年別の海上出入貨物トン数を持つテーブルです。2010〜2023年（2018年を除く）です。


    - 都道府県と港の行が同じ列に並ぶので、area_level で絞ってから合計してください'
  en: 'The tonnage of maritime cargo loaded and unloaded at each Class A port in the
    Port Survey, by port and year. It covers 2010 to 2023, except 2018.


    - Prefecture rows and port rows are in the same column, so filter by area_level
    before you sum.'
topics:
- e-stat
- 港湾調査
- 港湾統計
- 港湾
- 甲種港湾
- 貨物
- 取扱貨物量
- 輸出
- 輸入
- 移出
- 移入
- フェリー
primary_key:
- area_code
- flow_code
- time
sources:
- id: dbview-0003130803
  url: https://www.e-stat.go.jp/dbview?sid=0003130803
columns:
- name: area_code
  title:
    ja: 地域コード
    en: Area code
  description:
    ja: 港湾調査の港湾コード（5桁）。先頭2桁が都道府県コードで、末尾3桁が000の行は都道府県の計、それ以外は甲種港湾
    en: Port code of the Port Survey (5 digits). The first 2 digits are the prefecture
      code; rows with 000 in the last 3 digits are prefecture totals, others are Class
      A ports
- name: area_level
  title:
    ja: 地域の段
    en: Area tier
  description:
    ja: 2=都道府県の計、3=甲種港湾。県の行はその県の港の和なので、足すときはどちらかに絞る
    en: 2=prefecture total, 3=Class A port. A prefecture row is the sum of the ports
      of that prefecture, so filter to one of them when adding
- name: prefecture_code
  title:
    ja: 都道府県コード
    en: Prefecture code
  description:
    ja: area_code の先頭2桁（JIS の都道府県コード）
    en: First 2 digits of area_code (JIS prefecture code)
  entity: jp.prefecture
- name: prefecture
  title:
    ja: 都道府県名
    en: Prefecture name
  description:
    ja: 港が属する都道府県の名前
    en: Name of the prefecture to which the port belongs
- name: port_name
  title:
    ja: 港名
    en: Port name
  description:
    ja: 港の名前（名古屋、千葉 など）。都道府県の行は NULL
    en: Port name ("名古屋" (Nagoya), "千葉" (Chiba), etc.). NULL for prefecture rows
- name: flow_code
  title:
    ja: 輸移出入コード
    en: Export, outbound shipment and import code
  description:
    ja: 輸移出入のコード。100=合計、110=輸出、120=輸入、130=移出、140=移入。合計は4つの内訳の和に一致する
    en: Code of exports, imports and interregional shipments. 100=total, 110=exports,
      120=imports, 130=outgoing shipments, 140=incoming shipments. The total matches
      the sum of the 4 breakdowns
- name: flow_name
  title:
    ja: 輸移出入
    en: Export, outbound shipment and import
  description:
    ja: flow_code に対応する名称
    en: Name corresponding to flow_code
- name: time
  title:
    ja: 時間軸コード
    en: Time axis code
  description:
    ja: e-Stat の時間軸コード。2023000000 が2023年
    en: e-Stat time axis code. 2023000000 is 2023
- name: year
  title:
    ja: 年
    en: Year
  description:
    ja: time から切り出した西暦4桁。暦年
    en: 4-digit Western year extracted from time. Calendar year
- name: cargo_tons
  title:
    ja: 海上出入貨物トン数
    en: Tonnage of cargo moved in and out by sea
  description:
    ja: その港・年・輸移出入の貨物の総トン数（トン）。原典に輸送形態の計の行があればその値、無ければ一般と自動車航送船の和。どちらも「-」（該当数字がない）なら
      NULL
    en: Total tonnage (tons) of cargo for the port, year, and export/import/coastal
      shipment category. If the original source has a total row for transport modes,
      that value; otherwise the sum of general cargo and car ferry cargo. NULL if
      both are "-" (no applicable figure)
- name: is_cargo_tons_derived
  title:
    ja: 合計を補ったか
    en: Whether the total was filled in
  description:
    ja: true なら cargo_tons は原典の計ではなく、一般と自動車航送船の和で補った値
    en: If true, cargo_tons is not the total in the original source but a value supplemented
      by the sum of general cargo and car ferry cargo
- name: general_tons
  title:
    ja: 一般貨物トン数
    en: General cargo tonnage
  description:
    ja: 自動車航送船以外の船で運んだ貨物のトン数（トン）。原典が「-」なら NULL
    en: Tonnage of cargo carried by ships other than car ferries (tons). NULL if "-"
      in the original
- name: ferry_tons
  title:
    ja: 自動車航送船貨物トン数
    en: Tonnage of cargo carried by vehicle ferry
  description:
    ja: フェリーなど自動車航送船で運んだ貨物のトン数（トン）。原典が「-」なら NULL
    en: Tonnage (tons) of cargo carried by car ferries, etc. NULL if the original
      source shows "-"
- name: transshipment_tons
  title:
    ja: T/S貨物トン数
    en: T/S cargo tonnage
  description:
    ja: 一般貨物のうち、積み替え（T/S、トランシップ）の貨物のトン数（トン）。general_tons の内数。原典が「-」なら NULL
    en: Tonnage (tons) of transshipment (T/S) cargo within general cargo. Included
      in general_tons. NULL if the original source shows "-"
metrics:
- name: cargo_tons
  agg: sum
  expr: cargo_tons
- name: general_tons
  agg: sum
  expr: general_tons
- name: ferry_tons
  agg: sum
  expr: ferry_tons
- name: transshipment_tons
  agg: sum
  expr: transshipment_tons
---
# 港湾調査 港別の海上出入貨物トン数

| テーブル | 内容 | 主なカラム |
|---------|------|-----------|
| cargo_tonnage_by_port_annual | 甲種港湾の港別・輸移出入別・年次の海上出入貨物トン数（トン）。2010年〜（2018年を除く） | area_code / area_level / prefecture_code / prefecture / port_name / flow_code / flow_name / time / year / cargo_tons / cargo_tons_is_derived / general_tons / ferry_tons / transshipment_tons |

国土交通省の港湾調査（年報）のうち、甲種港湾の海上出入貨物表（トン数総数表）を取り込んでいます。
港ごとに輸出・輸入・移出・移入とその合計を1年1行で持ち、各年160〜166港と、その港を足した
都道府県の行が入ります。乙種港湾は入っていません。

```sql
-- 2023年に取扱貨物量が多い甲種港湾と、そのうち輸出入の割合
SELECT prefecture, port_name,
    max(cargo_tons) FILTER (WHERE flow_code = '100') AS cargo_tons,
    round(100.0 * sum(cargo_tons) FILTER (WHERE flow_code IN ('110', '120'))
        / max(cargo_tons) FILTER (WHERE flow_code = '100'), 1) AS foreign_pct
FROM e_stat.port.cargo_tonnage_by_port_annual
WHERE area_level = 3 AND year = 2023
GROUP BY prefecture, port_name
ORDER BY cargo_tons DESC
LIMIT 5;
```

名古屋が157,844,606トンで最も多く、千葉・苫小牧・横浜・北九州が続きます。輸出入の割合は横浜の70.7%、
名古屋の69.1%に対し、苫小牧は16.1%で、国内の移出入が大半です。

```sql
-- 甲種港湾の取扱貨物量の推移（全国）
SELECT year, sum(cargo_tons) AS cargo_tons
FROM e_stat.port.cargo_tonnage_by_port_annual
WHERE area_level = 3 AND flow_code = '100'
GROUP BY year
ORDER BY year;
```

2013年の2,740,016,979トンが最も多く、2023年は2,363,104,727トンです。

## 計の行が無い港は内訳から補っている

原典は輸送形態（一般・自動車航送船）ごとに値を持ち、その計の行を出さない港が多くあります。2023年は
165港のうち85港で計の行がありません。原典の計だけを足すと、2023年の合計は1,554,992,813トンに
とどまり、全国2位の千葉港も落ちます。cargo_tonnage_by_port_annual では、計の行が無いときに一般と自動車航送船の
和を cargo_tons に入れ、cargo_tons_is_derived を true にしています。一般と自動車航送船の値は
general_tons と ferry_tons にそのまま残しています。

## 都道府県の行と港の行が同じ列に並ぶ

area_level が2の行は都道府県の計で、その県の甲種港湾（area_level が3）の cargo_tons の和に、すべての年・
輸移出入で一致します（実測）。県をまたいで足すときも、港で足すときも、どちらかの段に絞ります。
輸移出入も flow_code が100の合計と、110〜140の輸出・輸入・移出・移入が並び、合計は4つの和に一致します。

## 2018年は収録していない

原典の2018年の値は崩れています。名古屋の計が2,272,043トン（前後の年は約1.9億トン）、自動車航送船が
63,860,975トン（前後の年は約400万トン）になっているほか、10県で県の行が港の和と合いません。
このため2018年は取り込んでいません。

出典: 国土交通省 港湾調査。
https://www.e-stat.go.jp/statistics/00600280

## 補足: port.cargo_tonnage_by_port_annual

港湾調査（年報）の甲種港湾の港別・年別の海上出入貨物トン数（トン）。
輸出・輸入・移出・移入とその合計を、港ごとに1年1行で持つ。
都道府県の行（area_level=2）と港の行（area_level=3）が同じ列に並び、県の行はその県の甲種港湾の和に一致する。
輸移出入も flow_code=100 の合計と内訳が並ぶ。
原典は自動車航送船の取扱いが無い港など、輸送形態の計の行を出さないことが多い。
そのときのcargo_tons は一般と自動車航送船の和で補い、cargo_tons_is_derived を true にする。
収録は2010〜2023年のうち2018年を除く13年で、各年160〜166港。
2018年は原典の値が崩れている（名古屋の計が前後の年の約80分の1になるなど）ので収録していない。

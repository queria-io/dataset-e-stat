---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: business_register.trial_establishments_by_city_and_industry_annual
title:
  ja: 市区町村別 産業大分類別の事業所数・従業者数（中間年経済構造統計の試算値）
  en: Establishments and employees by municipality and industry (major group), trial
    statistics for years between Economic Censuses
description:
  ja: '総務省統計局が事業所母集団データベースの年次フレームから試行的に集計した「中間年経済構造統計（試算値）」の事業所に関する集計 第1-2表です。全国・都道府県・市区町村ごとの事業所数・従業者数・常用雇用者数を、産業大分類別・経営組織別に持ちます。2022年と2023年（令和4年・令和5年の年次フレーム）を収録しています。


    - 試算値です。調査の結果ではなく、時点の違う調査結果と行政記録を集めた値です。従業者数は、経済構造実態調査や事業所・企業照会で把握した事業所はその年の6月1日現在、個人経営の事業所は令和3年経済センサス‐活動調査（2021年6月1日現在）の値です

    - 廃業の反映が少なく、事業所数は多めに出ます。統計局は利用上の注意で、行政記録では廃業の報告が励行されていないなどの理由で、新設数に比べて廃業数が少ないと説明しています

    - 地域・産業・経営組織の総数と内訳が同じ列に並ぶので、絞ってから合計してください


    そのほかの注意は、このテーブルのガイドにあります。'
  en: 'Table 1-2 on establishments of the "trial statistics on the economic structure
    for years between Economic Censuses", which the Statistics Bureau of Japan tabulates
    experimentally from the annual frame of the Establishment Frame Database. It has
    the number of establishments, persons engaged, and regular employees of the nation,
    prefectures, and municipalities, by industry (major group) and form of management.
    It covers 2022 and 2023 (the annual frames of Reiwa 4 and Reiwa 5).


    - These are trial figures. They are not survey results; they combine survey results
    and administrative records from different points in time. Persons engaged are
    as of June 1 of the year for establishments covered by the Economic Structure
    Survey or by inquiries to establishments and enterprises, and as of June 1, 2021
    (the 2021 Economic Census for Business Activity) for establishments run by individuals

    - Closures are underreported, so the number of establishments comes out high.
    The usage notes of the Statistics Bureau say that fewer closures than openings
    are recorded, because closures are not consistently reported in the administrative
    records

    - Totals and breakdowns of area, industry, and form of management are in the same
    column, so filter before you sum


    Other notes are in the guide for this table.'
topics:
- 中間年経済構造統計
- 事業所母集団データベース
- 総務省統計局
- 試算値
- 事業所数
- 従業者数
- 産業分類
- 市区町村
- 都道府県
temporal_coverage:
  start: '2022'
  end: '2023'
primary_key:
- year
- area_code
- industry_code
- organization_code
sources:
- id: intermediate-year-economic-structure-statistics
  title: 年次フレームを活用した中間年経済構造統計（試算値）（総務省統計局）
  url: https://www.stat.go.jp/info/kenkyu/jsdb/register_index.html
- id: statistics-bureau-terms
  title: 統計局ホームページの利用規約（公共データ利用規約 第1.0版）
  url: https://www.stat.go.jp/info/riyou.html
columns:
- name: year
  title:
    ja: 年
    en: Year
  description:
    ja: 年次フレームの年（西暦4桁）。2022=令和4年次フレーム、2023=令和5年次フレーム
    en: Year of the annual frame (4-digit Western year). 2022=Reiwa 4 annual frame,
      2023=Reiwa 5 annual frame
- name: area_code
  title:
    ja: 標準地域コード（5桁）
    en: Standard area code (5 digits)
  description:
    ja: 標準地域コード。全国は 00000、都道府県は 13000 のように市区町村部が 000。コードと名前は年次フレームの時点のもの（浜松市の区は2023年まで再編前の7区）
    en: Standard area code. 00000 for the whole country; prefectures have 000 in the
      municipality part, like 13000. Codes and names are as of the annual frame (the
      wards of Hamamatsu City are the 7 wards before reorganization up to 2023)
  entity: jp.city
- name: area_name
  title:
    ja: 地域名
    en: Area name
  description:
    ja: 地域の名称（全国／東京都／特別区部／千代田区／札幌市／札幌市中央区 など）
    en: Name of the area ("全国" (nationwide) / "東京都" (Tokyo) / "特別区部" (special ward
      area) / "千代田区" (Chiyoda City) / "札幌市" (Sapporo City) / "札幌市中央区" (Chuo Ward,
      Sapporo), etc.)
- name: area_level
  title:
    ja: 地域の粒度
    en: Area granularity
  description:
    ja: area_code の粒度。national=全国（1）、prefecture=都道府県（47）、municipality=市・町村・特別区部（1,719）、ward=政令指定都市の行政区・特別区（198）。日本全域をちょうど1回覆うのは
      prefecture だけ、または municipality だけで、どちらも合計が全国の値に一致する。ward は municipality の内訳で、足すと二重に数える
    en: Granularity of area_code. national=whole country (1), prefecture=prefecture
      (47), municipality=city, town, village and the special ward area (1,719), ward=ward
      of a designated city (administrative ward) and special ward (198). Only prefecture,
      or only municipality, covers all of Japan exactly once; in either case the total
      matches the national value. ward is a breakdown of municipality, and adding
      it counts twice
- name: parent_area
  title:
    ja: 上位地域の標準地域コード
    en: Standard area code of the parent area
  description:
    ja: 1つ上の階層の area_code。都道府県の親は全国、市・町村・特別区部の親は都道府県、行政区の親はその市、特別区の親は特別区部（13100）。全国は
      NULL
    en: area_code of the level one up. The parent of a prefecture is nationwide, of
      a city, town, village or the ward area the prefecture, of an administrative
      ward its city, of a special ward the ward area (13100). NULL for nationwide
- name: industry_code
  title:
    ja: 産業コード
    en: Industry code
  description:
    ja: 産業のコード。AS=全産業、AR=全産業（公務を除く）、AB=農林漁業、CR=非農林漁業（公務を除く）、C〜S=日本標準産業分類の大分類、G1・I2
      など=大分類の内訳
    en: Industry code. AS=all industries, AR=all industries (excluding public service),
      AB=agriculture, forestry and fisheries, CR=non-agricultural industries (excluding
      public service), C to S=Japan Standard Industrial Classification major groups,
      G1, I2, etc.=breakdowns of major groups
- name: industry_name
  title:
    ja: 産業名
    en: Industry name
  description:
    ja: industry_code に対応する産業の名称
    en: Name of the industry corresponding to industry_code
- name: industry_level
  title:
    ja: 産業分類の階層
    en: Industry classification level
  description:
    ja: 産業分類の階層の深さ。1=AS・AR・AB・CR、2=大分類（C〜S の17区分）、3=大分類の内訳（14区分）。AS = AR + S、CR =
      C〜R の和が全行で成り立つ。AB + CR は AR より小さい行がある（産業が分からない事業所は AR にだけ入る）。内訳の和も大分類より小さい行がある
    en: Depth of the industry classification hierarchy. 1=AS, AR, AB, CR, 2=major
      groups (17 divisions of C to S), 3=breakdowns of major groups (14 divisions).
      AS = AR + S and CR = sum of C to R hold in all rows. In some rows AB + CR is
      smaller than AR (establishments whose industry is unknown are included only
      in AR). In some rows the sum of breakdowns is also smaller than the major group
- name: parent_industry
  title:
    ja: 上位産業のコード
    en: Parent industry code
  description:
    ja: 1つ上の階層の industry_code。AR と S の親は AS、AB と CR の親は AR、C〜R の親は CR、内訳の親はその大分類。AS
      は NULL
    en: industry_code of the level one up. The parent of AR and S is AS, of AB and
      CR is AR, of C-R is CR, and of a breakdown its major division. NULL for AS
- name: organization_code
  title:
    ja: 経営組織コード
    en: Business organization code
  description:
    ja: 経営組織のコード。0=総数、1=民営、11=個人、12=法人、121=会社、122=会社以外の法人、13=法人でない団体、2=国、地方公共団体。末尾の1桁を除いたコードが上位の区分。総数
      = 民営 + 国、地方公共団体、法人 = 会社 + 会社以外の法人が全行で成り立つ。個人 + 法人 + 法人でない団体は民営より小さい行がある
    en: Code of the legal organization type. 0=total, 1=private, 11=individual, 12=corporation,
      121=company, 122=corporation other than a company, 13=organization without corporate
      status, 2=national and local governments. The code with the last digit removed
      is the parent category. total = private + national and local governments, and
      corporation = company + corporation other than a company, hold for all rows.
      In some rows individual + corporation + organization without corporate status
      is smaller than private
- name: organization
  title:
    ja: 経営組織
    en: Business organization
  description:
    ja: organization_code に対応する経営組織の名称
    en: Name of the management organization corresponding to organization_code
- name: establishments
  title:
    ja: 事業所数
    en: Number of establishments
  description:
    ja: 事業所数。該当する事業所が無い（原典が「-」）ときは 0
    en: Number of establishments. 0 when there is no applicable establishment (original
      source shows "-")
- name: employees
  title:
    ja: 従業者数
    en: Number of persons employed
  description:
    ja: 従業者数（人）。原典が「-」のときは 0
    en: Number of persons employed (persons). 0 when the source data shows "-"
- name: regular_employees
  title:
    ja: 常用雇用者数
    en: Number of regular employees
  description:
    ja: 従業者数のうち常用雇用者の数（人）。原典が「-」のときは 0
    en: Number of regular employees among persons employed (persons). 0 when the source
      data shows "-"
- name: source_url
  title:
    ja: 出典の URL
    en: Source URL
  description:
    ja: この行を読んだ Excel ファイルの URL
    en: URL of the Excel file from which this row was read
---
# 市区町村別 産業大分類別の事業所数・従業者数（中間年経済構造統計の試算値）

総務省統計局が事業所母集団データベースの年次フレームから試行的に集計した「中間年経済構造統計（試算値）」の事業所に関する集計 第1-2表です。全国・都道府県・市区町村ごとの事業所数・従業者数・常用雇用者数を、産業大分類別・経営組織別に持ちます。2022年と2023年（令和4年・令和5年の年次フレーム）を収録しています。

- 試算値です。調査の結果ではなく、時点の違う調査結果と行政記録を集めた値です。従業者数は、経済構造実態調査や事業所・企業照会で把握した事業所はその年の6月1日現在、個人経営の事業所は令和3年経済センサス‐活動調査（2021年6月1日現在）の値です
- 廃業の反映が少なく、事業所数は多めに出ます。統計局は利用上の注意で、行政記録では廃業の報告が励行されていないなどの理由で、新設数に比べて廃業数が少ないと説明しています
- 経済センサスと比べると総数が多くなります。全国の民営事業所数は、令和3年経済センサス‐活動調査が約516万、この表の2022年が約523万、2023年が約529万です。令和6年経済センサス‐基礎調査（確報）の参考表は約478万で、2023年の値はこれより約1割多くなっています
- 農業、林業と漁業の個人経営の事業所、家事サービス業、外国公務の事業所を含みません
- 地域・産業・経営組織の総数と内訳が同じ列に並ぶので、絞ってから合計してください
- 産業や経営組織が分からない事業所は上位の区分にだけ入るので、内訳を足しても上位の値に届かない行があります

# 毎月勤労統計調査 賃金・労働時間・雇用（全国・月次）

| テーブル | 内容 | 主な列 |
|---------|------|-----------|
| earnings_and_hours_by_industry_monthly | 1人平均の賃金（円）・労働時間・出勤日数と、常用労働者数。1960年1月〜 | year / month / industry_code / industry / industry_level / establishment_size_code / employment_type_code / total_cash_earnings_yen / scheduled_cash_earnings_yen / total_hours_worked / employees_at_month_end |
| earnings_and_hours_indexes_by_industry_monthly | 賃金・実質賃金・労働時間・常用雇用の指数と前年同月比、パートタイム労働者比率、入職率・離職率。1952年1月〜 | 上と同じキー / total_cash_earnings_index / total_cash_earnings_yoy_percent / real_total_cash_earnings_yoy_percent / regular_employment_index |
| source_files | 取得したファイルの一覧。1 行が 1 つのファイル | source_url / page_url / sha256 / bytes / retrieved_at |

厚生労働省の毎月勤労統計調査（全国調査）の長期時系列表です。調査の対象は、常用労働者を5人以上雇う事業所です。
確報の値で、毎月の確報で過去の月も改訂されるので、毎日の更新で全期間を取り直して置き換えます。都道府県別の値はありません。

## 3つの区分を絞る

産業・事業所規模・就業形態のそれぞれで、計と内訳が同じ列に並びます。ニュースで使われる
「5人以上・調査産業計・就業形態計」は、次の条件です。

```sql
-- 名目賃金と実質賃金の前年同月比（直近12か月）
SELECT year, month, total_cash_earnings_yoy_percent, real_total_cash_earnings_yoy_percent
FROM e_stat.monthly_labor.earnings_and_hours_indexes_by_industry_monthly
WHERE industry_code = 'TL' AND establishment_size_code = 'T' AND employment_type_code = '0'
ORDER BY year DESC, month DESC
LIMIT 12;
```

事業所規模は、T（5人以上）= 4（500人以上）+ 5（100〜499人）+ 7（30〜99人）+ 9（5〜29人）、
0（30人以上）= 4 + 5 + 7 です。T と 9 は1990年1月からあります。それより前は30人以上だけです。
指数のテーブルの規模は T と 0 だけです。

```sql
-- 大分類の産業別の所定内給与（2026年10月、5人以上、一般労働者）
SELECT industry, scheduled_cash_earnings_yen, employees_at_month_end
FROM e_stat.monthly_labor.earnings_and_hours_by_industry_monthly
WHERE year = 2026 AND month = 10
  AND industry_level = 'section' AND establishment_size_code = 'T' AND employment_type_code = '1'
ORDER BY scheduled_cash_earnings_yen DESC;
```

## 実数の水準には断層がある

調査事業所の入れ替えと、経済センサスに合わせた労働者数の更新（ベンチマーク更新）で、実数の水準が変わる月があります。
たとえば5人以上の本月末労働者数は、2023年12月の5,291万人から2024年1月の5,028万人に減っていますが、
これは労働者数の更新によるもので、雇用が260万人減ったのではありません。

- 常用雇用の指数は、この更新のときに過去の値も改訂されます
- 賃金と労働時間の指数は、労働者数の更新では過去の値を改訂しません。2024年の前年同月比は、更新後の労働者数で計算し直した
  2023年の値と比べているので、指数から計算した値と一致しません

伸びを見るときは、指数のテーブルの前年同月比の列を使います。

## 2004年から2019年5月までの値

500人以上の事業所の一部を抽出して調べていたのに必要な復元をしていなかったため、厚生労働省は値を作り直しています。
このテーブルの値は、次の作り直した値です。作り直す前の「従来の公表値」は含みません。

- 2004年1月〜2011年12月: 時系列比較のための推計値
- 2012年1月〜2019年5月: 再集計値

## 産業の区分と期間

産業分類は2010年1月に切り替わっています。それより前の月は、新旧の分類で労働者数の差が小さい産業だけがあるので、
大分類（`section`）の労働者数を足しても調査産業計になりません。2010年1月からは、500人以上を除いて一致します。
2010年1月からは、500人以上に鉱業，採石業，砂利採取業の行がありません。

中分類のうち次の5つは、2つの中分類を合わせた区分です。E09 = 09・10（食料品、飲料・たばこ・飼料）、E16 = 16・17（化学、石油・石炭）、
E32 = 32・20（その他の製造業、なめし革）、K68 = 68・69（不動産）、R89 = 89・90（自動車整備、機械等修理）。

`subtotal`（消費関連製造業・素材関連製造業・機械関連製造業・卸売業・小売業）は中分類をまとめた計なので、大分類とも中分類とも重なります。

## 空欄と 0

原典は、0 円の特別給与や所定外給与を空欄にしていることがあります。現金給与総額ときまって支給する給与が同じ額なら特別給与を 0 に、
パートタイム労働者で、きまって支給する給与と所定内給与が同じ額なら所定外給与を 0 にしています。所定外労働時間も同じです。
ほかの空欄は NULL です。

1961年2月の建設業と電気・ガス・熱供給・水道業（規模 4・5・7）の所定内労働時間と、1986年6月の非鉄金属製造業（規模 5）の所定内給与は、
原典で総実労働時間・きまって支給する給与と同じ値になっています。所定外は 0 ではなく NULL です。

所定内給与は1979年4月から、所定外給与は1986年1月からあります。

## 収録していない値

暦年の平均、季節調整値、賞与の支給事業所の割合などの賞与の集計、共通事業所の集計は含みません。実質賃金は調査産業計と製造業だけにあり、
消費者物価指数の「持家の帰属家賃を除く総合」で割った系列です。「総合」で割った系列は含みません。
指数の基準年は原典の改訂に従って変わります。2026年10月分までは2020年の平均が100です。

出典: 厚生労働省 毎月勤労統計調査（全国調査）。
https://www.mhlw.go.jp/toukei/list/30-1.html

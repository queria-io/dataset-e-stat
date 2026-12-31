# 全国家計構造調査 都道府県別・品目別の消費支出

| テーブル | 内容 | 主な列 |
|---------|------|-----------|
| expenditure_by_item_and_prefecture | 1世帯当たり1か月間の消費支出と、その内訳の品目（10大費目から細かい品目まで）。全国と都道府県、総世帯・二人以上の世帯・単身世帯。2024年 | area_code / household_type_code / item_code / item_name / item_level / item_parent / expenditure_yen / households |

2024年全国家計構造調査 家計総合集計の統計表 0004039817（第1-1表）のうち、全世帯・世帯主の性別平均で、全国と都道府県の消費支出の行です。

```sql
-- 都道府県別の消費支出と、食料の割合（総世帯）
SELECT area_name,
    max(expenditure_yen) FILTER (WHERE item_code = '2101') AS consumption_yen,
    round(100.0 * max(expenditure_yen) FILTER (WHERE item_code = '210101')
        / max(expenditure_yen) FILTER (WHERE item_code = '2101'), 1) AS food_pct
FROM e_stat.household_structure.expenditure_by_item_and_prefecture
WHERE area_level = 'prefecture' AND household_type_code = '0'
GROUP BY area_code, area_name
ORDER BY food_pct DESC;
```

## 10月と11月の支出の平均

値は2024年10月と11月の家計簿から集計した1か月間の額で、年間の平均ではありません。原典は、10月・11月の消費支出は年平均より
やや低い水準とみられ、季節による差は費目や地域でも異なりうると注記しています。光熱・水道の額を12倍して年間の額とみなすことはできません。
家計調査（household.expenditure_by_item）は毎月の調査で、対象の地域も県庁所在市などなので、額をそのまま比べないでください。

## 合計と内訳が同じ列に並ぶ

消費支出（2101、item_level 3）、10大費目（item_level 4）、その内訳（item_level 5〜8）が同じ列にあります。足すときは
`item_level = 4` に絞るか、`item_parent` で上位の品目を1つに絞ります。段は続き番号ではなく、段5の品目の内訳が段8になることがあります。
内訳の和と上位の品目は、丸めで最大3円ずれます。総世帯（0）と二人以上（1）・単身（2）も同じ列にあります。

households などの付帯値は、同じ地域・世帯の種類のすべての品目の行に同じ値が入ります。households（世帯数分布）は加重平均のウエイトです。
原典は「当該世帯属性の世帯数を推計したものではない」と注記しているので、世帯の数としては使わないでください。

## 標本の少ない行

標本調査なので、都道府県の単身世帯（集計世帯数は100世帯ほどの県もあります）や、自動車のように買う世帯の少ない品目はぶれが大きくなります。
expenditure_yen が NULL の行は、原典で「該当数字がない」とされた行です。

複数の県を合わせるときは households をウエイトにして加重平均します。NULL の行は支出 0 円として扱い、分母の households には含めます。

```sql
-- 東北6県を合わせた、単身世帯の品目別の支出
SELECT item_code, item_name,
    round(sum(households * coalesce(expenditure_yen, 0)) / sum(households)) AS expenditure_yen
FROM e_stat.household_structure.expenditure_by_item_and_prefecture
WHERE area_code BETWEEN '02000' AND '07000' AND household_type_code = '2'
GROUP BY item_code, item_name
ORDER BY item_code;
```

石川県と全国の値には、能登半島地震で調査の対象から除かれた輪島市・珠洲市・穴水町・能登町が含まれません。

出典: 総務省統計局 2024年（令和6年）全国家計構造調査。
https://www.e-stat.go.jp/dbview?sid=0004039817

調査時期・標本・石川県の扱いの出典: [令和6年全国家計構造調査 利用上の注意](https://www.stat.go.jp/data/zenkokukakei/2024/pdf/riyou2024.pdf)、世帯数分布の注記の出典: [用語の解説](https://www.stat.go.jp/data/zenkokukakei/2024/pdf/yougo2024.pdf)

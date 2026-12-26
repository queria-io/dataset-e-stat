# きのこの生産量（mushroom_production_by_prefecture_annual）

しいたけ・えのきたけ・ぶなしめじ・まつたけなどの生産量を、都道府県別・年別に2005〜2025年で収録します。1 行が年・品目・地域の組み合わせで、14,880行です。

出典: [林野庁 特用林産物生産統計調査](https://www.e-stat.go.jp/stat-search/files?toukei=00501004)

## 乾しいたけが多い県

```sql
SELECT area_name, dry_weight_t, production_t
FROM e_stat.forestry.mushroom_production_by_prefecture_annual
WHERE year = 2025 AND item = '乾しいたけ' AND prefecture_code IS NOT NULL
ORDER BY dry_weight_t DESC NULLS LAST
```

2025年は大分県の625.1tが最も多く、宮崎県の288.5t、熊本県の177.2tが続きます。全国は1,724.4tです（どれも乾燥した重さ）。

## 生の重さと乾燥した重さ

`production_t` は、どの品目も生の重さです。乾しいたけは乾燥した重さの7倍、乾きくらげ類は10倍で換算した公表値が入ります。乾物としての重さは `dry_weight_t` で見てください。

## 読み方の注意点

- `合計`・`しいたけ`・`きくらげ類`（2010年から）の行は、ほかの品目を足した値です。品目を足すときは `is_subtotal = false` に絞ります
- 2018年から、生産者が少ない県の値は秘匿されています（`symbol = 'x'`）。全国の量は `area_code = '00000'` の行で見てください
- きくらげ類の乾・生の内訳は2010年からです。たもぎたけは2009年までで、2010年からは `その他のきのこ` に含まれます

# 木材統計調査の素材生産量（roundwood_production_by_prefecture_annual）

すぎ・ひのき・からまつなどの丸太の生産量を、都道府県別・年別に2003〜2024年で収録します。1 行が年・樹種・地域の組み合わせで、9,504行です。「素材」は、製材・合板・木材チップの原料にする丸太のことです。

出典: [農林水産省 木材統計調査](https://www.e-stat.go.jp/stat-search/files?toukei=00500217)

## すぎの丸太が多い県

```sql
SELECT area_name, production_m3, sawnwood_m3, plywood_m3, wood_chips_m3
FROM e_stat.forestry.roundwood_production_by_prefecture_annual
WHERE year = 2024 AND species = 'すぎ' AND prefecture_code IS NOT NULL
ORDER BY production_m3 DESC NULLS LAST
```

2024年は宮崎県の173.3万立方メートルが最も多く、秋田県の101.5万、大分県の83.5万、岩手県の70.3万が続きます。宮崎県は2003年の95.8万立方メートルから増えています。

## 読み方の注意点

- 値は、丸太を伐り出した都道府県のものです。原典は、工場に入った国産の丸太を、入荷元の都道府県の生産量として数えています
- `合計` と `針葉樹` の行は、ほかの樹種を足した値です。樹種を足すときは `is_subtotal = false` に絞ります
- 原典は千立方メートル単位です。四捨五入のため、用途別や樹種別の値を足しても合計と一致しないことがあります
- 値が NULL のとき、`production_m3_symbol` などの列に理由があります。`-` は生産が無いこと、`x` は秘匿を表します
- 2003年の原典は広葉樹を なら・ぶな・その他 に分けています。ほかの年に無い内訳なので、広葉樹の計だけを収録しています

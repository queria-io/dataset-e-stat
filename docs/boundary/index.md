# 町丁・字等別境界データ（small_area_boundaries）

令和2年国勢調査の町丁・字等別の境界ポリゴンと、人口・世帯数を収録します。テーブルは `e_stat.boundary.small_area_boundaries`。境界と集計データは `key_code` で結合できる形になっています。

水面調査区は除外、同一 `key_code` に複数境界がある場合は代表（飛び地等を除外）のみを残しています。

## 列の使い方

`geometry` は空間型のため、テキストで確認したいときは `ST_AsText(geometry)` を使います。緯度経度だけなら `centroid_longitude` / `centroid_latitude` が手軽です。

## 1地域につき1行（末端の区画だけ）

`key_code` は町丁・字等が9桁、丁目に分かれている地域はその内訳が11桁です。同じ地域が両方の桁で入ることはなく、末端の区画だけが1行ずつ入っています。だから全行を素直に `SUM` して構いません。

| key_code の桁数 | 行数 | 人口 |
|---------------:|-----:|-----:|
| 9 | 72,371 | 45,312,627 |
| 11 | 148,232 | 80,833,449 |
| 2 | 87 | 0 |

2桁の 87 行は町丁・字等が割り当てられていないポリゴン（合計 27.4 km²）で、名称が空・人口0です。集計に混ぜたくないときは `LENGTH(key_code) > 2` で外します。

この構造は `census` スキーマと違います。census の `area_code` は市区町村・町丁字・その内訳の3階層すべてを持つので、結合するときは census 側を粒度で絞らないでください。詳しくは[小地域集計](../census/index.md)を参照してください。

## 市区町村別の人口集計

```sql
SELECT city_and_county, SUM(population) AS population, COUNT(*) AS areas
FROM e_stat.boundary.small_area_boundaries
WHERE prefecture = '東京都'
GROUP BY city_and_county
ORDER BY population DESC
LIMIT 10
```

## 特定の市区町村の町丁別人口

```sql
SELECT area_name, population, households, centroid_longitude, centroid_latitude
FROM e_stat.boundary.small_area_boundaries
WHERE city_and_county = 'つくば市'
ORDER BY population DESC
LIMIT 20
```

## 境界ポリゴンを取得（GIS 用途）

```sql
SELECT area_name, population, ST_AsText(geometry) AS wkt
FROM e_stat.boundary.small_area_boundaries
WHERE city_and_county = 'つくば市'
ORDER BY population DESC
LIMIT 5
```

# 1kmメッシュ境界（mesh_1km_boundaries）

標準地域メッシュ（JIS X 0410）の3次メッシュ（1kmメッシュ）の区画です。テーブルは `e_stat.boundary.mesh_1km_boundaries`。統計値は持たず、メッシュ単位の統計を地図化するときの器として使います。

- mesh_code: 3次メッシュコード（8桁）。メッシュ統計との結合キー
- mesh_80km_code / mesh_10km_code: 1次メッシュ（4桁）/ 2次メッシュ（6桁）のコード
- geometry: 区画のポリゴン（CRS: EPSG:4612）

1区画は緯度方向30秒・経度方向45秒。陸域を含む1次メッシュ 176 区画分を収録しています。

```sql
-- 1次メッシュ 5339（東京付近）の区画を取り出す
SELECT mesh_code, ST_AsText(geometry) AS wkt
FROM e_stat.boundary.mesh_1km_boundaries
WHERE mesh_80km_code = '5339'
LIMIT 5
```

# 250mメッシュ境界（mesh_250m_boundaries）

標準地域メッシュの4分の1地域メッシュ（250mメッシュ）の区画です。テーブルは `e_stat.boundary.mesh_250m_boundaries`。250mメッシュ統計（`census.population_by_mesh_250m`）を地図に載せるときに `mesh_code` で結合します。

- mesh_code: 250mメッシュコード（10桁）。上8桁が3次メッシュ、9桁目が500mメッシュ、10桁目が250mメッシュの位置（どちらも 1=南西、2=南東、3=北西、4=北東）
- mesh_1km_code / mesh_80km_code: 上位の3次メッシュ（8桁）と1次メッシュ（4桁）
- mesh_500m_code: 上9桁（500mメッシュ）
- geometry: 区画のポリゴン（CRS: EPSG:4612）。1区画は緯度方向7.5秒・経度方向11.25秒

mesh_1km の各区画を16に分けて作っています。統計GIS が配る250mメッシュ境界は、176 区画すべての1次メッシュで、mesh_1km の各区画を16に分けたものと区画の集合も座標も一致します。全国で 8,025,600 区画あるので、`mesh_80km_code` か `mesh_1km_code` で範囲を絞ってから使ってください。

```sql
-- 1次メッシュ 5339（東京付近）の250mメッシュ人口を区画のポリゴンと並べる
SELECT b.mesh_code, p.value AS population, ST_AsText(b.geometry) AS wkt
FROM e_stat.boundary.mesh_250m_boundaries AS b
JOIN e_stat.census.population_by_mesh_250m AS p
  ON p.mesh_code = b.mesh_code AND p.item_code = '0010'
WHERE b.mesh_80km_code = '5339'
LIMIT 5
```

## 補足: 境界データ（boundary スキーマ）

地図化・空間集計に使う区画のポリゴンです。統計値は持ちません。

mesh_1km は標準地域メッシュ（JIS X 0410）の区画そのものです。mesh_code は 8 桁の
3次メッシュコードで、上位から 1次メッシュ（約80km四方・4桁）、2次メッシュ
（約10km四方・2桁）、3次メッシュ（約1km四方・2桁）に分解できます。1次と2次は
mesh_80km_code（4桁）・mesh_10km_code（6桁）として持たせています。同じコード体系を使う
メッシュ統計と `mesh_code` で結合して地図に載せられます。1 区画の大きさは緯度方向
30 秒・経度方向 45 秒で、南鳥島・沖ノ鳥島を含む陸域の 1次メッシュ 176 区画分
（501,600 メッシュ）を収録しています。座標系は EPSG:4612 です。

mesh_250m は mesh_1km の各区画を 16 に分けた 4分の1地域メッシュ（250mメッシュ）です。
mesh_code は 10 桁で、上 8 桁が 3次メッシュコードです。

出典: 総務省統計局 統計GIS 境界データ。https://www.e-stat.go.jp/gis

## 補足: boundary.mesh_1km_boundaries

地域メッシュ統計の集計単位そのもので、統計値は持たない。
メッシュコードで各種メッシュ統計と結合して地図化・空間集計に使う。

## 補足: boundary.small_area_boundaries

境界ポリゴン・人口・世帯数を key_code で結合可能な形で提供。
水面調査区(HCODE=8154)を除外。
同一KEY_CODEに複数境界がある場合は代表(KIGO_E=E1)のみ残し、飛び地等の重複ポリゴン(E2以降)は除外済み。

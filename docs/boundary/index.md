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

# 飛び地・島を含む町丁・字等の位置検索（small_area_boundary_parts）

`e_stat.boundary.small_area_boundary_parts` は、2020年の町丁・字等の境界を、全国47都道府県の配布GMLの図形ごとに収録します。代表境界（E1または記号なし）と E2 以降を含み、地域コードが9桁（町丁・字等）または11桁（その内訳区画）の町丁・字等（HCODE=8101）を対象にします。水面調査区や町丁・字等のコードが割り当てられていない図形は対象外です。

たとえば石巻市鮎川浜にある島の点を、原典と同じ経度・緯度の順に指定して検索できます。

```sql
SELECT DISTINCT key_code, city_code, local_government_code, prefecture, city_and_county, area_name
FROM e_stat.boundary.small_area_boundary_parts
WHERE ST_Covers(geometry, ST_Point(141.56758835, 38.29123278))
```

同じ `key_code` に複数の図形があるため、人口などの集計と結合するときは位置検索で得た地域コードを重複排除します。境界線上の点や都道府県間で図形が重なる場所では、複数の地域が一致することがあります。都道府県をまたぐ飛び地は所属先の都道府県コードを持ちます。原典は都道府県間で図形を接合しておらず、境界線にずれや隙間がある場合があります。図形は原典どおりで、一部に `ST_IsValid` が偽を返す図形もあります。

`city_code` は2020年国勢調査時点の5桁の標準地域コードで、`local_government_code` は検査数字を付けた6桁のコードです。仙台市青葉区ならそれぞれ `04101` と `041017` です。政令指定都市の本市単位で集計するときは、行政区を本市に対応付けてください。代表境界表の `city_code` は都道府県内の3桁です。2つの境界表の結合には `key_code` を使います。

出典は e-Stat（政府統計の総合窓口）の[令和2年国勢調査 町丁・字等別境界データ](https://www.e-stat.go.jp/gis/statmap-search?page=1&type=2&aggregateUnitForBoundary=A&toukeiCode=00200521&toukeiYear=2020&serveyId=A002005212020&coordsys=1&format=gml&datum=2011)です。配布データから対象の図形・属性を抽出して作成しています。[定義書](https://www.e-stat.go.jp/help/data-definition-information/downloaddata/A002005212020.pdf)、[境界データの注意事項](https://www.e-stat.go.jp/sites/default/files/pdf/gis/notes/00200521.pdf)、[e-Stat利用規約](https://www.e-stat.go.jp/terms-of-use)を参照してください。

# 2015年の町丁・字等の境界（small_area_boundary_parts_2015）

`e_stat.boundary.small_area_boundary_parts_2015` は、平成27年国勢調査の町丁・字等の境界と人口・世帯数です。収録する図形の範囲と列は `small_area_boundary_parts` と同じで、`key_code` は2015年のコードです。同じコードでも、2020年までに境界や名前が変わった町丁・字等があります。2015年の小地域集計とは次のように結合します。

```sql
SELECT b.key_code, b.city_and_county, b.area_name, a.value AS population_total, b.geometry
FROM e_stat.boundary.small_area_boundary_parts_2015 AS b
INNER JOIN e_stat.census.population_by_age_and_small_area_2015 AS a
    ON a.area_code = b.key_code AND a.item_code = '0010'
WHERE b.city_code = '19202'
  AND coalesce(b.duplicate_symbol, 'E1') = 'E1'
```

`population` と `households` は代表の図形（E1または記号なし）の行だけに入ります。出典は e-Stat の[平成27年国勢調査 町丁・字等別境界データ](https://www.e-stat.go.jp/gis/statmap-search?page=1&type=2&aggregateUnitForBoundary=A&toukeiCode=00200521&toukeiYear=2015&serveyId=A002005212015&coordsys=1&format=gml&datum=2011)です。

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

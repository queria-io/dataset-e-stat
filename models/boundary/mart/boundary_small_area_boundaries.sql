{# 令和2年国勢調査 小地域(町丁・字等)の境界。商圏分析は、商圏の周り数 km の町丁目だけを
   centroid_longitude・centroid_latitude の範囲や key_code の前方一致で引く。key_code 順に並べると市区町村ごとに
   場所がまとまるので、行グループの統計で読む範囲を絞れる。
   形 (geometry) が 1 行あたり約 1.3KB あり、既定のままだと 23.2 万行が 4 つの行グループ
   (1 つ 65〜79MB) に入る。どこを引いても行グループを丸ごと読むことになるので、4,096 行に
   切る。設定はスキーマに付ける。dbt は __dbt_tmp の名前で書いてから改名するので、
   テーブルに付けると書き出しに効かない。この設定は catalog に残り、boundary スキーマの
   ほかの表 (メッシュ境界) にも効く。hook を消しても元には戻らない。 #}
{{ config(
    pre_hook="CALL {{ this.database }}.set_option('parquet_row_group_size', 4096, schema => '{{ this.schema }}')"
) }}
SELECT
    key_code,
    prefecture_code,
    prefecture,
    city_code,
    city_and_county,
    area_name,
    duplicate_symbol,
    enclave_symbol,
    island_symbol,
    population,
    households,
    centroid_longitude,
    centroid_latitude,
    area_m2,
    geometry
FROM {{ ref('stg_census_boundary') }}
-- hcode 8101=町丁・字等, 8154=水面調査区
WHERE hcode = 8101
  -- 重複なし(NULL)または代表境界(E1)のみ残し、飛び地等の重複ポリゴン(E2以降)を除外
  AND (duplicate_symbol IS NULL OR duplicate_symbol = 'E1')
-- 地域コード順に書き、行グループごとの経緯度 (centroid_longitude・centroid_latitude) の範囲を狭くする。
-- 範囲で絞って読むと、近くの町丁目が入った行グループだけを読める
ORDER BY key_code

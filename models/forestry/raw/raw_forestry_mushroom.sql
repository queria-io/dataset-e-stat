{# 特用林産物生産統計調査のきのこ類の生産量。main.py の build_forestry が毎回 e-Stat の統計表ファイルから
   取り直して data/forestry/ に書く。 #}
SELECT year, item, parent_item, is_subtotal, area, area_name, production_t, dry_weight_t, symbol, source_sha256
FROM read_parquet('data/forestry/mushroom.parquet')

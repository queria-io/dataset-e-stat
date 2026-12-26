{# 特用林産物生産統計調査の、きのこ以外の品目の生産量。main.py の build_forestry が毎回 e-Stat の統計表ファイルから
   取り直して data/forestry/ に書く。 #}
SELECT year, category, item, parent_item, is_subtotal, subset, area, area_name, production, unit, symbol, source_sha256
FROM read_parquet('data/forestry/special_product.parquet')

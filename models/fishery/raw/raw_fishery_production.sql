{# 漁業・養殖業生産統計の魚種別の生産量。main.py の build_fishery が毎回 e-Stat の統計表ファイルから
   取り直して data/fishery/ に書く。 #}
SELECT sector, year, species, parent_species, is_subtotal, area, area_name, quantity_t, symbol, source_sha256
FROM read_parquet('data/fishery/production.parquet')

{# 木材統計調査の用途別・樹種別の素材生産量。main.py の build_forestry が毎回 e-Stat の統計表ファイルから
   取り直して data/forestry/ に書く。 #}
SELECT
    year,
    species,
    parent_species,
    is_subtotal,
    area,
    area_name,
    production_m3,
    sawnwood_m3,
    plywood_m3,
    wood_chips_m3,
    production_m3_symbol,
    sawnwood_m3_symbol,
    plywood_m3_symbol,
    wood_chips_m3_symbol,
    source_sha256
FROM read_parquet('data/forestry/roundwood.parquet')

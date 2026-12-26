{# 全国がん登録の都道府県別・年齢階級別の罹患数。main.py の build_cancer_registry が毎回 e-Stat の統計表ファイルから
   取り直して data/cancer_registry/ に書く。 #}
SELECT year, site_code, site, sex, area, area_name, age_class, new_cases, source_sha256
FROM read_parquet('data/cancer_registry/incidence.parquet')

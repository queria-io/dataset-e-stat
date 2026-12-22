-- 住民基本台帳に基づく年齢階級別人口 (resident_registry パイプライン生成の Parquet)。
SELECT
    reference_date,
    year,
    resident_kind,
    area_level,
    lg_code,
    pref_name,
    municipality_name,
    sex,
    age_from,
    age_to,
    population
FROM read_parquet('data/resident_registry/population_by_age.parquet')

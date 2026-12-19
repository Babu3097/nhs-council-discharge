-- Need measures per upper-tier council: deprivation (IMD 2025 average score, higher = more deprived)
-- and the share of the population aged 65 and over (ONS mid-2025, sheet MYE2 - Persons).
CREATE OR REPLACE TABLE stg_need AS
SELECT i.ons_code, i.imd_avg_score, i.imd_rank_of_avg_score, a.pct_65_plus
FROM (SELECT "Upper Tier Local Authority District code (2024)" AS ons_code,
             TRY_CAST("IMD - Average score" AS DOUBLE) AS imd_avg_score,
             TRY_CAST("IMD - Rank of average score" AS INTEGER) AS imd_rank_of_avg_score
      FROM read_csv('data/raw/imd_utla.csv', all_varchar = true)) i
LEFT JOIN (SELECT Code AS ons_code, TRY_CAST(over65 AS DOUBLE) / TRY_CAST("All ages" AS DOUBLE) AS pct_65_plus
           FROM read_csv('data/raw/pop_mye2_age.csv', all_varchar = true)) a USING (ons_code);

-- One row per council: spend, population, spend per person, discharge delay measures.
-- Inner join on the ONS code; anything that fails to match is listed in council_unmatched.
CREATE OR REPLACE TABLE council_summary AS
SELECT
    d.ons_code, d.council_name, s.la_class, p.population_2024,
    s.asc_net_spend_gbp,
    ROUND(s.asc_net_spend_gbp / p.population_2024, 2)        AS asc_spend_per_person_gbp,
    d.discharges, d.bed_days_lost, d.months_with_data,
    ROUND(d.bed_days_lost / NULLIF(d.discharges, 0), 3)      AS bed_days_lost_per_discharge,
    d.avg_delay_days, d.pct_delay_21plus, d.pct_discharges_acceptable,
    n.imd_avg_score, n.imd_rank_of_avg_score, ROUND(n.pct_65_plus, 4) AS pct_65_plus
FROM stg_discharge d
JOIN stg_spend s       USING (ons_code)
JOIN stg_population p  USING (ons_code)
LEFT JOIN stg_need n   USING (ons_code);

CREATE OR REPLACE TABLE council_unmatched AS
SELECT d.ons_code, d.council_name, s.ons_code IS NOT NULL AS in_spend, p.ons_code IS NOT NULL AS in_population
FROM stg_discharge d
LEFT JOIN stg_spend s USING (ons_code)
LEFT JOIN stg_population p USING (ons_code)
WHERE s.ons_code IS NULL OR p.ons_code IS NULL;

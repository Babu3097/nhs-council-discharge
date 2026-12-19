-- One row per upper-tier council for September 2026, pivoted from the long "Measure" layout.
-- Keep only the 'UTLA Aggregate' rows (the 174k 'mapped to UTLA' rows are provider detail).
CREATE OR REPLACE TABLE stg_discharge AS
SELECT
    "Upper Tier Local Authority Code"  AS ons_code,
    "Upper Tier Local Authority"       AS council_name,
    MAX(CASE WHEN Measure = 'Total Discharges for UTLA from acceptable trusts'
             THEN TRY_CAST(Value AS DOUBLE) END)                                  AS discharges,
    MAX(CASE WHEN Measure = 'Total bed days lost due to delayed discharge'
             THEN TRY_CAST(Value AS DOUBLE) END)                                  AS bed_days_lost,
    MAX(CASE WHEN Measure = 'Average days from Discharge Ready Date to date of discharge (inc 0 day delays)'
             THEN TRY_CAST(Value AS DOUBLE) END)                                  AS avg_delay_days,
    MAX(CASE WHEN Measure = '% of patients discharged where, between the Discharge Ready Date and Discharge Date, there is a delay of 21 days or more'
             THEN TRY_CAST(Value AS DOUBLE) END)                                  AS pct_delay_21plus,
    MAX(CASE WHEN Measure = '% of all UTLA discharges that are from acceptable trusts '
             THEN TRY_CAST(Value AS DOUBLE) END)                                  AS pct_discharges_acceptable
FROM read_csv('data/raw/drd_sep2026.csv', all_varchar = true)
WHERE "Data Type" = 'UTLA Aggregate'
GROUP BY 1, 2;

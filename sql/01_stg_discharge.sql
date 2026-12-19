-- Monthly rows: one per upper-tier council per month (April 2024 to March 2025), pivoted from the
-- long "Measure" layout. Only 'UTLA Aggregate' rows are used (the 'mapped to UTLA' rows are provider detail).
-- The month comes from the file name because the Date column is inconsistent (e.g. 'Apr-24').
CREATE OR REPLACE TABLE stg_discharge_month AS
SELECT
    regexp_extract(filename, 'drd_(\d{4})_(\w+)\.csv', 2) || ' ' || regexp_extract(filename, 'drd_(\d{4})_(\w+)\.csv', 1) AS month,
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
FROM read_csv('data/raw/drd_20*.csv', all_varchar = true, union_by_name = true, filename = true)
WHERE "Data Type" = 'UTLA Aggregate'
GROUP BY 1, 2, 3;

-- Twelve-month view per council (same column names as before, so later steps do not change).
-- Averages are weighted by discharges; coverage is the average share of discharges from acceptable trusts.
CREATE OR REPLACE TABLE stg_discharge AS
SELECT
    ons_code, ANY_VALUE(council_name) AS council_name,
    SUM(discharges)                                            AS discharges,
    SUM(bed_days_lost)                                         AS bed_days_lost,
    SUM(avg_delay_days * discharges) / NULLIF(SUM(discharges) FILTER (WHERE avg_delay_days IS NOT NULL), 0) AS avg_delay_days,
    SUM(pct_delay_21plus * discharges) / NULLIF(SUM(discharges) FILTER (WHERE pct_delay_21plus IS NOT NULL), 0) AS pct_delay_21plus,
    AVG(pct_discharges_acceptable)                             AS pct_discharges_acceptable,
    COUNT(discharges)                                          AS months_with_data
FROM stg_discharge_month
GROUP BY ons_code;

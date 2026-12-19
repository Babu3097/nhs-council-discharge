-- Adult social care net current expenditure, 2024-25 (year_ending 202503), in pounds thousands.
-- status 'submitted' = a real council return; 'total' rows are regional/class totals, so we drop them.
CREATE OR REPLACE TABLE stg_spend AS
SELECT
    ONS_code                        AS ons_code,
    LA_name                         AS la_name,
    LA_class                        AS la_class,
    TRY_CAST(RS_asc_net_exp AS DOUBLE) * 1000 AS asc_net_spend_gbp
FROM read_csv('data/raw/ro_timeseries.csv', all_varchar = true)
WHERE year_ending = '202503' AND status = 'submitted';

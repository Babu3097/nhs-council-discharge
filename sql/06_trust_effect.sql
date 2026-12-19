-- How much of a council's delay is explained by WHICH hospital trusts its patients use?
-- 1) trust_rate: bed days lost per discharge for each trust over the 12 months (all of the trust's patients).
-- 2) council_trust_mix: for each council, the number of its patients discharged from each trust.
-- 3) council_expected: the council's delay rate if each of its patients had the average delay of their trust.
CREATE OR REPLACE TABLE trust_rate AS
SELECT "Code" AS trust_code, ANY_VALUE("Organisation Name") AS trust_name,
       SUM(CASE WHEN Measure = 'Number of patients discharged in total' THEN TRY_CAST(Value AS DOUBLE) END) AS discharges,
       SUM(CASE WHEN Measure = 'Total bed days lost due to delayed discharge' THEN TRY_CAST(Value AS DOUBLE) END) AS bed_days_lost
FROM read_csv('data/raw/drd_20*.csv', all_varchar = true, union_by_name = true)
WHERE "Data Type" = 'Provider'
GROUP BY 1;
ALTER TABLE trust_rate ADD COLUMN bed_days_per_discharge DOUBLE;
UPDATE trust_rate SET bed_days_per_discharge = bed_days_lost / NULLIF(discharges, 0);

CREATE OR REPLACE TABLE council_trust_mix AS
SELECT "Upper Tier Local Authority Code" AS ons_code, "Code" AS trust_code,
       SUM(TRY_CAST(Value AS DOUBLE)) AS patients
FROM read_csv('data/raw/drd_20*.csv', all_varchar = true, union_by_name = true)
WHERE "Data Type" = 'Provider activity mapped to UTLA' AND Measure = 'Total Discharges of UTLA patients from provider'
GROUP BY 1, 2;

CREATE OR REPLACE TABLE council_expected AS
SELECT m.ons_code,
       SUM(m.patients * t.bed_days_per_discharge) / SUM(m.patients) AS expected_bed_days_per_discharge,
       SUM(m.patients) AS patients_mapped,
       COUNT(*) AS trusts_used,
       MAX(m.patients) / SUM(m.patients) AS largest_trust_share
FROM council_trust_mix m
JOIN trust_rate t USING (trust_code)
WHERE t.bed_days_per_discharge IS NOT NULL
GROUP BY m.ons_code;

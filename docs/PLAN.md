# Plan and progress log

## Decisions so far
- Main spending year: 2024-25 (final). Population: mid-2024.
- Discharge data: use the `UTLA Aggregate` rows; ignore the 174k `Provider activity mapped to UTLA` rows until needed.
- Keep raw files out of git (big); `src/download_data.py` re-creates them.

## Next steps
1. Load the three files into DuckDB; write a staging SQL file for each in `sql/`.
2. Create one table: council code, name, spending, population, spend per person, delay measures.
3. Check for gaps and outliers (Isles of Scilly, City of London are tiny populations).
4. Explore; write findings with limits.

## Log
- 17 Dec 2026: raw files downloaded, join on ONS code tested (153 of 153 match).
- 19 Dec 2026: staging SQL (sql/01-03) and council_summary (sql/04) built with `python src/build.py`. All 153 councils join to spend and population; 0 unmatched.
  - Data quality: 17 councils have under 80% of discharges from acceptable trusts, or fewer than 100 discharges (Isles of Scilly 11, City of London 14, Newcastle 90 with only 4.6% acceptable). Excluded from comparisons: 136 councils remain.
  - First look (136 councils): adult social care spend per person vs bed days lost per discharge, correlation 0.27 (weak, positive). Not causal: need age and deprivation before reading anything into it.
  - Limits to state: spending is 2024-25, discharge is September 2026 only (one month), population mid-2024.
- 19 Dec 2026: deprivation (IMD 2025 file 11, upper-tier v2) and age 65+ (ONS mid-2025 MYE2) added as `stg_need`; council_summary now has imd_avg_score and pct_65_plus (153 of 153 matched).
  - Result (136 councils): delay vs deprivation r = -0.17 (more deprived councils have slightly FEWER delay days); delay vs share 65+ r = 0.21; spend vs deprivation 0.23; spend vs 65+ 0.29.
  - Regression on standardised variables, delay on spend + IMD + age65: spend 0.31 (95% CI about 0.13 to 0.49), IMD -0.23, age65 0.05; R-squared 0.13. So need does NOT explain the spend/delay link; most variation is unexplained (trust-level and provider factors, a single month).
  - Next: check the £188 outlier; write findings with limits; consider using all 12 months of discharge data to reduce single-month noise.
- 19 Dec 2026: switched discharge data from one month (Sept 2026) to twelve (April 2024 to March 2025, revised editions), so it matches the 2024-25 spending year exactly. `stg_discharge_month` has 1,836 rows (153 councils x 12); `stg_discharge` is the 12-month total per council. Sept 2026 file kept in data/raw but no longer used.
  - Coverage rule changed: use councils with >80% average acceptable-trust coverage and at least 1,000 discharges over the year: 127 of 153 councils. (Worst coverage: Cumberland 16%, Bolton 19%, Wigan 24%.)
  - Result (127 councils): spend vs delay correlation 0.17 (was 0.27 on one month); delay vs deprivation -0.17; delay vs 65+ 0.12.
  - Regression (standardised): spend 0.23 (95% CI about 0.04 to 0.42), IMD -0.23, age65 0.00; R-squared 0.08. So the spend/delay link shrinks and is only borderline once we use a full year; need explains almost nothing.
  - Outlier checked: Thurrock spends £188 per person on adult social care (£34.1m for 181k people), far below every other council (next lowest about £314). Not verified why (could be how its return is classified); I have not changed the data. Dropping it, correlation falls from 0.17 to 0.135. Say this in the write-up.
- 19 Dec 2026: README rewritten with findings and limits; manager note in docs/MANAGER_NOTE.md. Dashboard step dropped for now.
- 19 Dec 2026: Thurrock checked. Its ASC net spend by year (£k): 2022-23 62,282; 2023-24 65,445; 2024-25 34,144; 2025-26 83,119, so 2024-25 is an anomaly. Flagged `spend_anomaly` in council_summary and excluded; 126 councils. Spend/delay r 0.135; regression spend 0.20 (0.01 to 0.39), IMD -0.23, age 0.00, R2 0.07. README and manager note updated.
- 19 Dec 2026: trust-level look added (sql/06, chart 06): trust mix explains ~85% of council delay variance (r 0.92); partly arithmetic. Spend adds ~nothing once trusts known.

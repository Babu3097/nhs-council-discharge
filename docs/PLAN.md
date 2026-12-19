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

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

# NHS and council data: does adult social care spending relate to hospital discharge delays?

**A learning project on real public data.** I am using it to practise joining messy public datasets, cleaning them with SQL and Python, and writing findings a manager could use. It is not a finished analysis yet, and the status table below says what is done.

## The question

Do councils that spend more on adult social care (per person) have shorter delays when hospital patients are ready to go home?

## Data (all open, Open Government Licence)

| Source | What it gives | Join key |
|---|---|---|
| NHS England, Discharge Ready Date (monthly CSV) | Delay measures by council area (Upper Tier Local Authority) | ONS area code |
| MHCLG, Revenue Outturn time series | Net adult social care spending per council, 2017-18 to 2025-26 (`RS_asc_net_exp`, £ thousand) | ONS area code |
| ONS, mid-year population estimates (mid-2025 edition) | Population by council, mid-2024 and mid-2025 | ONS area code |

Checked so far: all three share the ONS area code. 153 of 153 council areas in the discharge data match the 2024-25 spending data and the population file. For 2025-26 spending, three councils (Barnsley, Sheffield, Dudley) had no figure at the time of download.

## Plan

1. Download the raw files (`python3 src/download_data.py`).
2. Clean and reshape each file (the discharge CSV has about 185,000 rows, most of them provider-level detail).
3. Join on ONS code; compute spending per person (2024-25 spending with the mid-2024 population).
4. Explore the relationship, with care about what it can and cannot show.
5. Build a short dashboard for Greater Manchester against the England picture.
6. Write a one-page note for a manager.

## Status

| Step | Status |
|---|---|
| Data found and join tested | Done |
| Cleaning and SQL | Not started |
| Analysis | Not started |
| Dashboard | Not started |
| Manager note | Not started |

## Limits to keep in mind

- Delays have many causes. Adult social care is one of them, so a pattern here would not prove cause.
- Only trusts that submitted acceptable data are in the discharge figures.
- 2025-26 council spending was still incomplete when downloaded, so the main analysis uses 2024-25.

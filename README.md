# NHS and council data: does adult social care spending relate to hospital discharge delays?

A learning project on real public data: join three messy open datasets, clean them with SQL, check the
result honestly, and say what the data can and cannot show.

## Short answer

**Not much.** Across 126 English councils, those that spend more per person on adult social care have
only slightly longer delays, and the link is weak (correlation 0.135). Deprivation and age do not
explain it. Together, spending, deprivation and age explain about 7% of the variation in delays.
Delays look driven by something this data does not contain, probably hospital-level factors.

![Spend vs delay](outputs/02_spend_vs_delay.png)

## The question

Do councils that spend more on adult social care (per person) have shorter delays when hospital
patients are ready to go home?

## Findings (126 councils, April 2024 to March 2025)

1. **Delays are small on average but uneven.** The median council loses 0.74 bed days per discharge;
   the range is 0.11 to 2.02.
2. **Spending per person varies widely** (middle 80% of councils: about £370 to £510), and council type
   (unitary, metropolitan, London, county) explains little of that ([chart](outputs/04_spend_by_type.png)).
3. **No clear pattern between the two.** Councils grouped into four equal groups by spend have average
   delays of 0.84, 0.79, 0.70 and 0.97 bed days per discharge, from lowest to highest spend. That is not
   a steady trend.
4. **Need does not explain it.** More deprived councils have slightly *fewer* delay days (r = -0.18), and
   councils with more people aged 65+ slightly more (r = 0.11) ([chart](outputs/05_delay_vs_need.png)).
5. **With all three in one regression** (standardised), the spend effect is about 0.20 (95% range roughly
   0.01 to 0.39), deprivation -0.23, age 0.00, R-squared 0.07. The spend effect is borderline, not strong.
6. **One council is left out as a data anomaly.** Thurrock's 2024-25 adult social care spend is £34m
   (£188 per person), about half its 2023-24 figure (£65m) and its 2025-26 figure (£83m). I could not
   find the reason (it could be a one-off accounting item), so I excluded it from the analysis and
   flagged it in the data (`spend_anomaly`). Including it would raise the spend/delay correlation
   from 0.135 to 0.17, so the result is sensitive to this single council.

## Where the delays actually come from: hospitals

Delays happen in hospital trusts, so I also looked at which trusts each council's patients use
(`sql/06_trust_effect.sql`). For each council I worked out the delay it would have if every patient had
the average delay of their trust, and compared that with its actual delay.

![Trust effect](outputs/06_trust_effect.png)

- The trust-based figure matches the council's actual delay very closely (r = 0.92, explaining about
  85% of the differences between councils). Spend, deprivation and age explain about 7%.
- Adding spend, deprivation and age on top barely helps (85% to 86%), and the spend effect shrinks to about 0.1.
- Trusts differ a lot: among 129 trusts with at least 2,000 discharges, the middle 80% lose between
  0.30 and 1.60 bed days per discharge.
- **Be careful reading this.** It is partly arithmetic: a council's patients ARE the trusts' patients, so a
  council served by slow trusts will look slow almost by definition. The useful point is the direction:
  the differences sit in hospitals, and council spending adds almost nothing once the trusts are known.
  It does not show that hospitals cause delays or that councils cannot affect them.

## What I changed my mind about

My first look used a single month (September 2026) and gave r = 0.27. With a full year that matched
the spending year, it fell to 0.17, and to 0.135 once the Thurrock anomaly was removed. A single month was mostly noise, which is why I added the other
eleven months.

## Data (all open, Open Government Licence)

| Source | What it gives | Join key |
|---|---|---|
| NHS England, Discharge Ready Date (12 monthly CSVs, April 2024 to March 2025, revised editions) | Discharges and bed days lost by council area (Upper Tier Local Authority) | ONS area code |
| MHCLG, Revenue Outturn time series | Net adult social care spending, 2024-25 (`RS_asc_net_exp`) | ONS area code |
| ONS, mid-year population estimates | Population mid-2024 (spend per person); share aged 65+ from mid-2025 | ONS area code |
| MHCLG, English indices of deprivation 2025 (file 11, upper-tier, v2) | Average deprivation score by council | ONS area code |

All 153 councils in the discharge data match every other source (0 unmatched).

## How it works

```
src/download_data.py   download raw files into data/raw (not in git)
src/build.py           export spreadsheets to CSV, run sql/*.sql in order into data/clean/discharge.duckdb
sql/01_stg_discharge.sql   monthly and 12-month discharge measures per council
sql/02_stg_spend.sql       adult social care spend, 2024-25
sql/03_stg_population.sql  population
sql/04_stg_need.sql        deprivation and share aged 65+
sql/05_council_summary.sql one row per council, joined; plus a list of unmatched councils
sql/06_trust_effect.sql    delay by trust, and each council's delay expected from its trusts
src/charts.py          the charts in outputs/
```

Run it:

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python src/download_data.py    # about 600 MB of downloads
.venv/bin/python src/build.py
.venv/bin/python src/charts.py
.venv/bin/python -m pytest -q            # sanity checks on the built data
```

## Data-quality choices

- Discharge data counts only trusts that submitted acceptable data. A council is used only if, on
  average, more than 80% of its discharges came from such trusts and it had at least 1,000 discharges
  over the year. That keeps 127 of 153 councils (126 once Thurrock is removed); the worst coverage is Cumberland (16%), Bolton (19%)
  and Wigan (24%) ([chart](outputs/01_data_coverage.png)).
- The `Date` column in the NHS files is inconsistent (for example "Apr-24"), so the month comes from
  the file name.
- Rows marked as totals in the spending data are dropped; only councils' own returns are used.

## Limits

- **Correlation is not cause.** Even a strong pattern here would not show that spending changes delays.
- **Council level hides the mechanism.** Delays happen at hospitals, and a council's patients use many
  trusts (median 86, though one trust usually accounts for most). The trust to council mapping is the NHS's, which I have not checked.
- **Spending is a year total; delays are a year of monthly figures.** Both cover April 2024 to March 2025.
- **Spending is net spend, not need-adjusted** and councils classify costs slightly differently.
- **Age share is mid-2025** while population is mid-2024.
- **No time-series check.** I have not tested whether spending changes are followed by delay changes.

## Possible next steps

- Test other need measures (disability, the share living alone) and care-home capacity.
- Look at a trust's delay against the spending of the councils it serves (a trust-level view).
- Find out what happened to Thurrock's 2024-25 return (it is half the year before and after).

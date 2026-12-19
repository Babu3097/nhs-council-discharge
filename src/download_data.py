"""Download the three public source files into data/raw/.

Run:  python3 src/download_data.py
All sources are open government data (Open Government Licence).
"""
from pathlib import Path
from urllib.request import urlretrieve

RAW = Path(__file__).resolve().parent.parent / "data" / "raw"

FILES = {
    # NHS England: Discharge Ready Date, monthly CSV (September 2026 edition).
    "drd_sep2026.csv": "https://www.england.nhs.uk/statistics/wp-content/uploads/sites/2/2026/11/Discharge-Ready-Date-monthly-data-csv-September-2026.csv",
    # MHCLG: Revenue Outturn time series, 2017-18 to 2025-26.
    "ro_timeseries.csv": "https://assets.publishing.service.gov.uk/media/6b1963d0aa474bcabefc4493/Revenue_Outturn_time_series_data_v4.1.csv",
    # ONS: mid-year population estimates, mid-2025 edition (sheet MYE4).
    "ons_mye25.xlsx": "https://www.ons.gov.uk/file?uri=/peoplepopulationandcommunity/populationandmigration/populationestimates/datasets/estimatesofthepopulationforenglandandwales/mid20252023localauthorityboundaries/mye25tablesew.xlsx",
    # MHCLG: English indices of deprivation 2025, File 11 (upper-tier local authority summaries, v2).
    "imd2025_utla.xlsx": "https://assets.publishing.service.gov.uk/media/6917414ab49cc44345161802/File_11_-_IoD2025_Local_Authority_District_Summaries__upper-tier__v2.xlsx",
}

# Twelve months matching the 2024-25 spending year (April 2024 to March 2025, revised editions,
# all published July 2025).
DRD_MONTHS = [("April", 2024), ("May", 2024), ("June", 2024), ("July", 2024), ("August", 2024),
              ("September", 2024), ("October", 2024), ("November", 2024), ("December", 2024),
              ("January", 2025), ("February", 2025), ("March", 2025)]
for _m, _y in DRD_MONTHS:
    FILES[f"drd_{_y}_{_m}.csv"] = (
        "https://www.england.nhs.uk/statistics/wp-content/uploads/sites/2/2025/07/"
        "Discharge-Ready-Date-monthly-data-csv-" + _m + "-" + str(_y) + "-Revised.csv")

if __name__ == "__main__":
    RAW.mkdir(parents=True, exist_ok=True)
    for name, url in FILES.items():
        dest = RAW / name
        if dest.exists():
            print("already have", name)
            continue
        print("downloading", name)
        urlretrieve(url, dest)

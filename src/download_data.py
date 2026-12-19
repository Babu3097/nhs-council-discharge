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

if __name__ == "__main__":
    RAW.mkdir(parents=True, exist_ok=True)
    for name, url in FILES.items():
        dest = RAW / name
        if dest.exists():
            print("already have", name)
            continue
        print("downloading", name)
        urlretrieve(url, dest)

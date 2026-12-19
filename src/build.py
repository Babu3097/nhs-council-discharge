"""Build data/clean/discharge.duckdb: export the population sheet, then run sql/*.sql in order."""
import csv
from pathlib import Path

import duckdb
import openpyxl

ROOT = Path(__file__).resolve().parent.parent
RAW, DB = ROOT / "data" / "raw", ROOT / "data" / "clean" / "discharge.duckdb"


def export_population() -> None:
    ws = openpyxl.load_workbook(RAW / "ons_mye25.xlsx", read_only=True)["MYE4"]
    rows = list(ws.iter_rows(values_only=True))
    start = next(i for i, r in enumerate(rows) if r[0] == "Code")
    with open(RAW / "pop_mye4.csv", "w", newline="") as f:
        csv.writer(f).writerows(r for r in rows[start:] if r[0])


def export_need() -> None:
    """IMD sheet -> csv, and population aged 65+ from the single-year-of-age sheet -> csv."""
    wb = openpyxl.load_workbook(RAW / "imd2025_utla.xlsx", read_only=True)
    with open(RAW / "imd_utla.csv", "w", newline="") as f:
        csv.writer(f).writerows(wb["IMD"].iter_rows(values_only=True))
    rows = list(openpyxl.load_workbook(RAW / "ons_mye25.xlsx", read_only=True)["MYE2 - Persons"].iter_rows(values_only=True))
    start = next(i for i, r in enumerate(rows) if r[0] == "Code")
    head = rows[start]
    first65 = head.index("65")
    with open(RAW / "pop_mye2_age.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Code", "All ages", "over65"])
        for r in rows[start + 1:]:
            if r[0]:
                w.writerow([r[0], r[3], sum(x for x in r[first65:] if isinstance(x, (int, float)))])


def main() -> None:
    export_population()
    export_need()
    con = duckdb.connect(str(DB))
    for f in sorted((ROOT / "sql").glob("0*.sql")):
        con.execute(f.read_text())
        print("ran", f.name)
    for t in ("stg_discharge_month", "stg_discharge", "stg_spend", "stg_population", "stg_need", "council_summary", "council_unmatched"):
        print(f"{t:18} {con.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0]:>5} rows")
    con.close()


if __name__ == "__main__":
    import os
    os.chdir(ROOT)
    main()

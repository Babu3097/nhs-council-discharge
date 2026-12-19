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


def main() -> None:
    export_population()
    con = duckdb.connect(str(DB))
    for f in sorted((ROOT / "sql").glob("0*.sql")):
        con.execute(f.read_text())
        print("ran", f.name)
    for t in ("stg_discharge", "stg_spend", "stg_population", "council_summary", "council_unmatched"):
        print(f"{t:18} {con.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0]:>5} rows")
    con.close()


if __name__ == "__main__":
    import os
    os.chdir(ROOT)
    main()

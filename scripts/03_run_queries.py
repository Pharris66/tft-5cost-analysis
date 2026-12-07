"""
Step 3: Run every query in the sql/ folder and save the results for Tableau.

Each sql/<name>.sql file becomes output/<name>.csv.

Run from the project folder:
    python scripts/03_run_queries.py
"""

import sqlite3
from pathlib import Path

import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_DIR / "data" / "tft.db"
SQL_DIR = PROJECT_DIR / "sql"
OUTPUT_DIR = PROJECT_DIR / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

if not DB_PATH.exists():
    raise SystemExit("data/tft.db not found. Run scripts/02_build_database.py first.")

pd.set_option("display.width", 160)
pd.set_option("display.max_columns", 12)
pd.set_option("display.max_colwidth", 60)

with sqlite3.connect(DB_PATH) as conn:
    for sql_file in sorted(SQL_DIR.glob("*.sql")):
        result = pd.read_sql_query(sql_file.read_text(), conn)
        out_file = OUTPUT_DIR / f"{sql_file.stem}.csv"
        result.to_csv(out_file, index=False)
        print(f"\n=== {sql_file.name}  ->  output/{out_file.name}  ({len(result)} rows) ===")
        print(result.head(10).to_string(index=False))

print("\nDone. Open the CSVs in output/ with Tableau Public (see docs/TABLEAU_GUIDE.md).")

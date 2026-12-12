"""
build_database.py
-----------------
Step 1 of the project pipeline.

    raw Excel  ->  clean + validate  ->  CSV star schema (Power BI)  ->  SQLite (SQL / Streamlit)

Run from the project root:
    python scripts/build_database.py
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from src.config import PROCESSED_DIR                     # noqa: E402
from src.data_loader import load_all_raw                 # noqa: E402
from src.database import build_database                  # noqa: E402
from src.preprocessing import run_pipeline               # noqa: E402

# Files exported for Power BI (star schema, one CSV per table)
POWERBI_EXPORTS = {
    "fact_visit": "transaction", "dim_user": "user", "dim_attraction": "item",
    "dim_attraction_type": "type", "dim_visit_mode": "mode", "dim_country": "country",
    "dim_region": "region", "dim_continent": "continent", "dim_city": "city",
}


def main() -> None:
    print("1/4  Loading raw Excel files …")
    raw = load_all_raw()

    print("2/4  Cleaning + feature engineering …")
    tables = run_pipeline(raw)

    print("3/4  Writing processed CSVs …")
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    for fname, key in POWERBI_EXPORTS.items():
        tables[key].to_csv(PROCESSED_DIR / f"{fname}.csv", index=False)
    tables["master"].to_csv(PROCESSED_DIR / "master_visits.csv", index=False)
    tables["quality_log"].to_csv(PROCESSED_DIR / "data_quality_log.csv", index=False)

    print("4/4  Building SQLite warehouse …")
    db = build_database(tables)
    print(f"Done -> {db}")
    print(tables["quality_log"].to_string(index=False))


if __name__ == "__main__":
    main()

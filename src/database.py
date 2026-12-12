"""
database.py
-----------
Builds the SQLite warehouse from cleaned DataFrames (using sql/01_schema.sql so
the DDL lives in one place) and exposes *safe* query helpers.

The Streamlit "SQL Playground" uses ``run_readonly_query``: the connection is
opened in SQLite read-only mode **and** statements are screened, so users can
experiment freely without being able to modify or delete data.
"""
from __future__ import annotations

import re
import sqlite3
from pathlib import Path
from typing import Dict, Tuple

import pandas as pd

from .config import DB_PATH, SQL_DIR

# Columns written to each table (order matches the DDL)
TABLE_COLUMNS = {
    "dim_continent": ("continent", ["ContinentId", "Continent"]),
    "dim_region": ("region", ["RegionId", "Region", "ContinentId"]),
    "dim_country": ("country", ["CountryId", "Country", "RegionId"]),
    "dim_city": ("city", ["CityId", "CityName", "CountryId"]),
    "dim_attraction_type": ("type", ["AttractionTypeId", "AttractionType"]),
    "dim_attraction": ("item", ["AttractionId", "Attraction", "AttractionTypeId", "AttractionType",
                                "AttractionCityId", "AttractionCityName", "AttractionAddress"]),
    "dim_visit_mode": ("mode", ["VisitModeId", "VisitMode"]),
    "dim_user": ("user", ["UserId", "ContinentId", "RegionId", "CountryId", "CityId",
                          "CityCountryMismatch"]),
    "fact_visit": ("transaction", ["TransactionId", "UserId", "AttractionId", "VisitMode",
                                   "VisitYear", "VisitMonth", "VisitDate", "Quarter", "Season",
                                   "Rating", "IsRepeatVisit", "IsCovidPeriod"]),
    "data_quality_log": ("quality_log", ["Table", "Issue", "Rows Affected", "Action Taken"]),
}

# Anything that could change data or the schema is blocked in the playground
_FORBIDDEN = re.compile(
    r"\b(insert|update|delete|drop|alter|create|replace|attach|detach|pragma|vacuum|reindex)\b",
    re.IGNORECASE)


def build_database(tables: Dict[str, pd.DataFrame], db_path: Path = DB_PATH) -> Path:
    """Create the SQLite database from the cleaned tables. Returns the path."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    schema = (SQL_DIR / "01_schema.sql").read_text(encoding="utf-8")
    with sqlite3.connect(db_path) as con:
        con.executescript(schema)
        for table, (key, cols) in TABLE_COLUMNS.items():
            df = tables[key][cols].copy()
            if "VisitDate" in df:
                df["VisitDate"] = pd.to_datetime(df["VisitDate"]).dt.strftime("%Y-%m-%d")
            df.to_sql(table, con, if_exists="append", index=False)
        con.execute("ANALYZE")
    return db_path


def get_connection(db_path: Path = DB_PATH, readonly: bool = True) -> sqlite3.Connection:
    """Open a connection. Read-only by default (URI mode=ro)."""
    if readonly:
        return sqlite3.connect(f"file:{db_path}?mode=ro", uri=True, check_same_thread=False)
    return sqlite3.connect(db_path, check_same_thread=False)


def validate_sql(sql: str) -> Tuple[bool, str]:
    """Allow a single SELECT / WITH statement only. Returns (ok, message)."""
    cleaned = re.sub(r"--.*?$|/\*.*?\*/", "", sql, flags=re.S | re.M).strip().rstrip(";")
    if not cleaned:
        return False, "The query is empty."
    if ";" in cleaned:
        return False, "Please run one statement at a time."
    if not re.match(r"^(select|with)\b", cleaned, re.IGNORECASE):
        return False, "Only SELECT (or WITH … SELECT) queries are allowed in the playground."
    if _FORBIDDEN.search(cleaned):
        return False, "Statements that modify data or schema are blocked."
    return True, cleaned


def run_readonly_query(sql: str, db_path: Path = DB_PATH, max_rows: int = 5000) -> pd.DataFrame:
    """Validate and run a query; results are capped at ``max_rows`` rows."""
    ok, msg = validate_sql(sql)
    if not ok:
        raise ValueError(msg)
    with get_connection(db_path) as con:
        return pd.read_sql_query(f"SELECT * FROM ({msg}) LIMIT {int(max_rows)}", con)


def list_tables(db_path: Path = DB_PATH) -> pd.DataFrame:
    """Return every table / view with its row count and column list (schema browser)."""
    with get_connection(db_path) as con:
        objs = pd.read_sql_query(
            "SELECT name, type FROM sqlite_master WHERE type IN ('table','view') "
            "AND name NOT LIKE 'sqlite_%' ORDER BY type, name", con)
        rows = []
        for name, typ in objs.itertuples(index=False):
            cols = pd.read_sql_query(f'PRAGMA table_info("{name}")', con)["name"].tolist()
            n = con.execute(f'SELECT COUNT(*) FROM "{name}"').fetchone()[0]
            rows.append({"Object": name, "Type": typ, "Rows": n, "Columns": ", ".join(cols)})
    return pd.DataFrame(rows)

"""
sql_library.py
--------------
Parses ``sql/03_analysis_queries.sql`` into structured query objects.

Each query block in the .sql file is introduced by ``-- @id:`` and carries
``@section / @title / @insight / @why / @action`` metadata. Parsing the file
(instead of duplicating SQL in Python) keeps one source of truth: edit the
.sql file and the Streamlit "SQL Insights" page updates automatically.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import List

from .config import SQL_DIR

_META = re.compile(r"^--\s*@(\w+):\s*(.*)$")


@dataclass
class SQLQuery:
    id: str
    section: str
    title: str
    insight: str
    why: str
    action: str
    sql: str


def parse_sql_file(path: Path = SQL_DIR / "03_analysis_queries.sql") -> List[SQLQuery]:
    """Return every annotated query in file order."""
    text = path.read_text(encoding="utf-8")
    queries, meta, body = [], {}, []

    def flush():
        if meta.get("id") and body:
            sql = "\n".join(body).strip().rstrip(";").strip()
            queries.append(SQLQuery(sql=sql, **{k: meta.get(k, "") for k in
                                    ("id", "section", "title", "insight", "why", "action")}))

    for line in text.splitlines():
        m = _META.match(line.strip())
        if m:
            if m.group(1) == "id":            # a new block starts
                flush()
                meta, body = {}, []
            meta[m.group(1)] = m.group(2).strip()
        elif meta.get("id"):
            if line.strip().startswith("/*") and "====" in line:
                continue                       # section banner, not SQL
            body.append(line)
    flush()
    return queries

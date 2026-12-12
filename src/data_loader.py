"""
data_loader.py
--------------
Thin, well-tested layer for reading the 10 raw Excel files.
Keeping I/O separate from cleaning makes each step easy to unit-test.
"""
from __future__ import annotations

from functools import lru_cache
from typing import Dict

import pandas as pd

from .config import RAW_DIR, RAW_FILES


def load_raw_table(name: str) -> pd.DataFrame:
    """Load one raw table by its logical name (e.g. ``"transaction"``).

    Raises
    ------
    KeyError
        If ``name`` is not one of the keys in ``config.RAW_FILES``.
    FileNotFoundError
        If the Excel file is missing from ``data/raw``.
    """
    if name not in RAW_FILES:
        raise KeyError(f"Unknown table '{name}'. Valid: {sorted(RAW_FILES)}")
    path = RAW_DIR / RAW_FILES[name]
    if not path.exists():
        raise FileNotFoundError(f"Expected raw file at {path}")
    df = pd.read_excel(path)
    # Normalise column names: strip stray whitespace that Excel sometimes adds
    df.columns = [str(c).strip() for c in df.columns]
    return df


@lru_cache(maxsize=1)
def load_all_raw() -> Dict[str, pd.DataFrame]:
    """Load every raw table once and cache the result (Excel reads are slow)."""
    return {name: load_raw_table(name) for name in RAW_FILES}

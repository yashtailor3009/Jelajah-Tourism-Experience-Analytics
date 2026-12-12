"""
data.py
-------
Cached data + model loaders for the Streamlit app.

If the processed data or models are missing (e.g. first run on Streamlit
Cloud), ``ensure_artifacts`` rebuilds them automatically from data/raw, so the
app is one-command deployable.
"""
from __future__ import annotations

import json
import subprocess
import sys

import joblib
import pandas as pd
import streamlit as st

from src.config import DB_PATH, MODEL_DIR, PROCESSED_DIR, ROOT_DIR
from src.ml_models import load_bundle


def ensure_artifacts() -> None:
    """Run the pipeline scripts if their outputs are missing."""
    if not DB_PATH.exists() or not (PROCESSED_DIR / "master_visits.csv").exists():
        with st.spinner("First run: cleaning data and building the SQL warehouse …"):
            subprocess.run([sys.executable, str(ROOT_DIR / "scripts" / "build_database.py")],
                           check=True)
    if not (MODEL_DIR / "model_metrics.json").exists():
        with st.spinner("First run: training the machine-learning models …"):
            subprocess.run([sys.executable, str(ROOT_DIR / "scripts" / "train_models.py")],
                           check=True)


@st.cache_data(show_spinner=False)
def load_master() -> pd.DataFrame:
    return pd.read_csv(PROCESSED_DIR / "master_visits.csv", parse_dates=["VisitDate"])


@st.cache_data(show_spinner=False)
def load_table(name: str) -> pd.DataFrame:
    return pd.read_csv(PROCESSED_DIR / f"{name}.csv")


def _retrain() -> None:
    subprocess.run([sys.executable, str(ROOT_DIR / "scripts" / "train_models.py")], check=True)


@st.cache_resource(show_spinner=False)
def load_models() -> dict:
    """Load the persisted models; retrain if they were pickled by another sklearn version."""
    try:
        return _load_models()
    except Exception:                                  # version mismatch / corrupt file
        with st.spinner("Re-training models for your scikit-learn version …"):
            _retrain()
        return _load_models()


def _load_models() -> dict:
    rec = joblib.load(MODEL_DIR / "recommender.joblib")
    rec.master = load_master()                 # re-attach (not pickled to keep file small)
    return {"reg": load_bundle("rating_regressor"), "clf": load_bundle("mode_classifier"),
            "rec": rec,
            "metrics": json.loads((MODEL_DIR / "model_metrics.json").read_text())}

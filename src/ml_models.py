"""
ml_models.py
------------
Two supervised models from the project brief:

* **Rating regression**      – predict the 1-5 rating a traveller will give.
* **Visit-mode classification** – predict whether a trip is Business / Couples /
  Family / Friends / Solo (useful for targeting the right package).

Design choices (and why)
~~~~~~~~~~~~~~~~~~~~~~~~
* **No target leakage.** Aggregates such as "attraction average rating" are
  learned on the *training split only* (``FeatureBuilder.fit``) and then applied
  to the test split. Computing them on the full data would leak test ratings
  into training and inflate scores.
* **HistGradientBoosting** handles integer-coded categoricals natively, is fast
  on ~50k rows and needs no scaling.
* **Honest baselines.** Every metric is reported next to a naive baseline
  (predict the mean / the most common class) so the *lift* is visible.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.metrics import (accuracy_score, f1_score, mean_absolute_error,
                             mean_squared_error, r2_score)
from sklearn.model_selection import train_test_split

from .config import MODEL_DIR, RANDOM_STATE

CATEGORICAL = ["ContinentId", "RegionId", "CountryId", "AttractionId",
               "AttractionTypeId", "VisitMonth"]
NUMERIC = ["VisitYear", "AttrMeanRating", "AttrVisitShare", "TypeMeanRating",
           "CountryMeanRating", "UserPriorVisits"]
MODE_NAMES = {1: "Business", 2: "Couples", 3: "Family", 4: "Friends", 5: "Solo"}


# --------------------------------------------------------------------------- #
# Feature engineering (fit on train only)
# --------------------------------------------------------------------------- #
@dataclass
class FeatureBuilder:
    """Learns target-based aggregates on training data, applies them anywhere."""
    smoothing: int = 20                      # Bayesian shrinkage strength
    maps: Dict[str, pd.Series] = field(default_factory=dict)
    global_mean: float = 4.0

    def _smoothed_mean(self, df: pd.DataFrame, key: str) -> pd.Series:
        """Mean rating per group, shrunk toward the global mean for small groups."""
        g = df.groupby(key)["Rating"].agg(["sum", "count"])
        return (g["sum"] + self.smoothing * self.global_mean) / (g["count"] + self.smoothing)

    def fit(self, train: pd.DataFrame) -> "FeatureBuilder":
        self.global_mean = float(train["Rating"].mean())
        self.maps["AttrMeanRating"] = self._smoothed_mean(train, "AttractionId")
        self.maps["TypeMeanRating"] = self._smoothed_mean(train, "AttractionTypeId")
        self.maps["CountryMeanRating"] = self._smoothed_mean(train, "CountryId")
        self.maps["AttrVisitShare"] = train["AttractionId"].value_counts(normalize=True)
        return self

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        X = df[CATEGORICAL + ["VisitYear"]].copy()
        X["AttrMeanRating"] = df["AttractionId"].map(self.maps["AttrMeanRating"])
        X["TypeMeanRating"] = df["AttractionTypeId"].map(self.maps["TypeMeanRating"])
        X["CountryMeanRating"] = df["CountryId"].map(self.maps["CountryMeanRating"])
        X["AttrVisitShare"] = df["AttractionId"].map(self.maps["AttrVisitShare"]).fillna(0)
        X = X.fillna({c: self.global_mean for c in
                      ["AttrMeanRating", "TypeMeanRating", "CountryMeanRating"]})
        # Number of earlier visits by the same user (uses only *past* info)
        X["UserPriorVisits"] = df["UserPriorVisits"].values
        return X[CATEGORICAL + NUMERIC]


def add_prior_visits(master: pd.DataFrame) -> pd.DataFrame:
    """Count each user's visits that happened *before* the current one."""
    m = master.sort_values(["UserId", "VisitDate", "TransactionId"]).copy()
    m["UserPriorVisits"] = m.groupby("UserId").cumcount()
    return m.sort_index()


def _cat_mask(X: pd.DataFrame) -> List[bool]:
    return [c in CATEGORICAL for c in X.columns]


# --------------------------------------------------------------------------- #
# Training
# --------------------------------------------------------------------------- #
def train_rating_regressor(master: pd.DataFrame) -> dict:
    """Train + evaluate the rating model. Returns a bundle with model and metrics."""
    df = add_prior_visits(master)
    tr, te = train_test_split(df, test_size=0.2, random_state=RANDOM_STATE)
    fb = FeatureBuilder().fit(tr)
    Xtr, Xte = fb.transform(tr), fb.transform(te)
    # VisitMode is known at prediction time for the regressor
    Xtr["VisitMode"], Xte["VisitMode"] = tr["VisitMode"].values, te["VisitMode"].values

    model = HistGradientBoostingRegressor(
        max_iter=300, learning_rate=0.05, max_leaf_nodes=31, l2_regularization=1.0,
        categorical_features=_cat_mask(Xtr) , random_state=RANDOM_STATE)
    model.fit(Xtr, tr["Rating"])
    pred = np.clip(model.predict(Xte), 1, 5)
    base = np.full(len(te), tr["Rating"].mean())

    metrics = {
        "R2": r2_score(te["Rating"], pred),
        "MAE": mean_absolute_error(te["Rating"], pred),
        "RMSE": float(np.sqrt(mean_squared_error(te["Rating"], pred))),
        "Baseline_MAE": mean_absolute_error(te["Rating"], base),
        "Baseline_RMSE": float(np.sqrt(mean_squared_error(te["Rating"], base))),
        # Business framing: can we spot an unhappy visitor (rating <= 3)?
        "Unhappy_Recall@3.8": float(((pred < 3.8) & (te["Rating"] <= 3)).sum()
                                    / max((te["Rating"] <= 3).sum(), 1)),
    }
    return {"model": model, "features": fb, "columns": list(Xtr.columns), "metrics": metrics}


def train_mode_classifier(master: pd.DataFrame) -> dict:
    """Train + evaluate the visit-mode model."""
    df = add_prior_visits(master)
    tr, te = train_test_split(df, test_size=0.2, random_state=RANDOM_STATE,
                              stratify=df["VisitMode"])
    fb = FeatureBuilder().fit(tr)
    Xtr, Xte = fb.transform(tr), fb.transform(te)

    model = HistGradientBoostingClassifier(
        max_iter=300, learning_rate=0.05, max_leaf_nodes=31, l2_regularization=1.0,
        class_weight="balanced", categorical_features=_cat_mask(Xtr),
        random_state=RANDOM_STATE)
    model.fit(Xtr, tr["VisitMode"])
    pred = model.predict(Xte)
    majority = tr["VisitMode"].mode()[0]
    proba = model.predict_proba(Xte)
    top2 = np.argsort(proba, axis=1)[:, -2:]
    top2_acc = np.mean([y in model.classes_[t] for y, t in zip(te["VisitMode"], top2)])

    metrics = {
        "Accuracy": accuracy_score(te["VisitMode"], pred),
        "Macro_F1": f1_score(te["VisitMode"], pred, average="macro"),
        "Weighted_F1": f1_score(te["VisitMode"], pred, average="weighted"),
        "Top2_Accuracy": float(top2_acc),
        "Baseline_Accuracy": accuracy_score(te["VisitMode"], np.full(len(te), majority)),
        "Baseline_Macro_F1": f1_score(te["VisitMode"], np.full(len(te), majority),
                                      average="macro"),
    }
    return {"model": model, "features": fb, "columns": list(Xtr.columns), "metrics": metrics}


# --------------------------------------------------------------------------- #
# Persistence + inference helpers (used by Streamlit)
# --------------------------------------------------------------------------- #
def save_bundle(bundle: dict, name: str) -> None:
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(bundle, MODEL_DIR / f"{name}.joblib")


def load_bundle(name: str) -> dict:
    return joblib.load(MODEL_DIR / f"{name}.joblib")


def make_input_row(continent_id: int, region_id: int, country_id: int,
                   attraction_id: int, attraction_type_id: int, year: int,
                   month: int, prior_visits: int = 0) -> pd.DataFrame:
    """Build a one-row frame in the raw format FeatureBuilder expects."""
    return pd.DataFrame([{
        "ContinentId": continent_id, "RegionId": region_id, "CountryId": country_id,
        "AttractionId": attraction_id, "AttractionTypeId": attraction_type_id,
        "VisitMonth": month, "VisitYear": year, "UserPriorVisits": prior_visits}])


def predict_rating(bundle: dict, row: pd.DataFrame, visit_mode: int) -> float:
    X = bundle["features"].transform(row)
    X["VisitMode"] = visit_mode
    return float(np.clip(bundle["model"].predict(X[bundle["columns"]])[0], 1, 5))


def predict_mode_proba(bundle: dict, row: pd.DataFrame) -> pd.Series:
    X = bundle["features"].transform(row)[bundle["columns"]]
    p = bundle["model"].predict_proba(X)[0]
    return pd.Series(p, index=[MODE_NAMES[c] for c in bundle["model"].classes_]
                     ).sort_values(ascending=False)

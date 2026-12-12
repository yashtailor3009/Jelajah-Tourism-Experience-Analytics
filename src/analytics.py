"""
analytics.py
------------
Reusable, filter-aware KPI and aggregation functions.

The Streamlit dashboards call these on the *filtered* master table, so every
number on screen reacts to the sidebar filters. They are deliberately small and
pure (DataFrame in, DataFrame/scalar out) so they are easy to test.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Sequence

import pandas as pd

from .config import MONTH_NAMES


# --------------------------------------------------------------------------- #
# Filtering
# --------------------------------------------------------------------------- #
@dataclass
class Filters:
    years: tuple = (2013, 2022)
    continents: Optional[Sequence[str]] = None
    modes: Optional[Sequence[str]] = None
    cities: Optional[Sequence[str]] = None
    types: Optional[Sequence[str]] = None


def apply_filters(df: pd.DataFrame, f: Filters) -> pd.DataFrame:
    """Apply sidebar filters. ``None`` or empty selection means 'all'."""
    mask = df["VisitYear"].between(*f.years)
    for col, values in [("Continent", f.continents), ("VisitModeName", f.modes),
                        ("AttractionCityName", f.cities), ("AttractionType", f.types)]:
        if values:
            mask &= df[col].isin(values)
    return df[mask]


# --------------------------------------------------------------------------- #
# KPIs
# --------------------------------------------------------------------------- #
def net_satisfaction(ratings: pd.Series) -> float:
    """% of 4-5 ratings minus % of 1-2 ratings (NPS-style, range -100..+100)."""
    if ratings.empty:
        return 0.0
    return 100 * ((ratings >= 4).mean() - (ratings <= 2).mean())


def kpis(df: pd.DataFrame) -> dict:
    """Headline numbers for the KPI cards."""
    if df.empty:
        return {k: 0 for k in ["visits", "travellers", "avg_rating", "nss",
                               "promoters", "detractors", "attractions", "top_attraction"]}
    return {
        "visits": len(df),
        "travellers": df["UserId"].nunique(),
        "avg_rating": df["Rating"].mean(),
        "nss": net_satisfaction(df["Rating"]),
        "promoters": 100 * (df["Rating"] >= 4).mean(),
        "detractors": 100 * (df["Rating"] <= 2).mean(),
        "attractions": df["AttractionId"].nunique(),
        "top_attraction": df["Attraction"].value_counts().idxmax(),
    }


def group_summary(df: pd.DataFrame, by, min_visits: int = 1) -> pd.DataFrame:
    """Visits, share, average rating, detractor % and NSS for any grouping."""
    g = df.groupby(by, observed=True)["Rating"]
    out = pd.DataFrame({
        "Visits": g.size(),
        "Avg Rating": g.mean(),
        "Detractor %": g.apply(lambda r: 100 * (r <= 2).mean()),
        "Net Satisfaction": g.apply(net_satisfaction),
    })
    out["Share %"] = 100 * out["Visits"] / out["Visits"].sum()
    return out[out["Visits"] >= min_visits].reset_index().sort_values("Visits", ascending=False)


def monthly_profile(df: pd.DataFrame) -> pd.DataFrame:
    """Visits and rating by calendar month, in calendar order."""
    out = (df.groupby("VisitMonth")
             .agg(Visits=("Rating", "size"), AvgRating=("Rating", "mean"),
                  Season=("Season", "first"))
             .reindex(range(1, 13)).reset_index())
    out["Month"] = [MONTH_NAMES[m - 1] for m in out["VisitMonth"]]
    return out


def mode_mix(df: pd.DataFrame, by: str) -> pd.DataFrame:
    """Percentage of each visit mode within each group (rows sum to 100)."""
    ct = pd.crosstab(df[by], df["VisitModeName"], normalize="index") * 100
    return ct.loc[ct.sum(axis=1) > 0]


def co_visit_matrix(df: pd.DataFrame, top_n: int = 10) -> pd.DataFrame:
    """Number of travellers who visited both attractions (top-N attractions)."""
    top = df["Attraction"].value_counts().head(top_n).index
    ua = df[df["Attraction"].isin(top)][["UserId", "Attraction"]].drop_duplicates()
    onehot = pd.crosstab(ua["UserId"], ua["Attraction"]).clip(upper=1)
    m = onehot.T @ onehot
    for a in m.index:
        m.loc[a, a] = 0
    return m.loc[top, top]


def user_segments(df: pd.DataFrame) -> pd.DataFrame:
    """One-time / Occasional / Loyal split with share of travellers vs visits."""
    per_user = df.groupby("UserId")["Rating"].agg(["size", "mean"])
    seg = pd.cut(per_user["size"], [0, 1, 3, 10_000],
                 labels=["One-time", "Occasional (2-3)", "Loyal (4+)"])
    out = per_user.groupby(seg, observed=True).agg(
        Travellers=("size", "size"), Visits=("size", "sum"), AvgRating=("mean", "mean"))
    out["% Travellers"] = 100 * out["Travellers"] / out["Travellers"].sum()
    out["% Visits"] = 100 * out["Visits"] / out["Visits"].sum()
    return out.reset_index().rename(columns={"size": "Segment"})

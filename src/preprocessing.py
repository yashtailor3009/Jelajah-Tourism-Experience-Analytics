"""
preprocessing.py
----------------
Cleaning, validation and feature engineering for the tourism dataset.

Every public function is *pure*: it takes DataFrames in and returns new
DataFrames out (inputs are never mutated). The pipeline is orchestrated by
``run_pipeline()``, which also returns a data-quality log so that every fix we
apply is documented and reproducible.

Data-quality issues discovered during profiling (and how they are handled)
---------------------------------------------------------------------------
1. Lookup tables use id 0 with the value "-" as a placeholder  -> renamed "Unknown".
2. City 6879 has a missing name                                -> "Unknown City".
3. 4 users have a missing CityId                               -> set to 0 (Unknown).
4. 20 users have a ContinentId that contradicts their country  -> geography rebuilt
   top-down from CountryId (Country -> Region -> Continent is the trusted chain).
5. Item.AttractionCityId uses local codes 1/2/3 that point to cities in Cameroon
   in City.xlsx, while the addresses are clearly Indonesian    -> remapped to the
   real Bali / Malang / Yogyakarta CityIds (see config.ATTRACTION_CITY_MAP).
6. Updated_Item.xlsx adds 1,668 synthetic rows ("Main Street, -, -", text type
   ids such as "Museum") with ZERO transactions               -> excluded from
   analytics, reported only.
7. 5,142 transactions repeat the same user + attraction + month -> kept (they have
   distinct TransactionIds = genuine repeat visits) but flagged ``IsRepeatVisit``.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List

import numpy as np
import pandas as pd

from .config import ATTRACTION_CITY_MAP, MONTH_NAMES, SEASON_MAP

UNKNOWN = "Unknown"


# --------------------------------------------------------------------------- #
# Data-quality log
# --------------------------------------------------------------------------- #
@dataclass
class QualityLog:
    """Collects every issue found and the action taken, for the report/app."""
    entries: List[dict] = field(default_factory=list)

    def add(self, table: str, issue: str, rows: int, action: str) -> None:
        self.entries.append({"Table": table, "Issue": issue,
                             "Rows Affected": int(rows), "Action Taken": action})

    def to_frame(self) -> pd.DataFrame:
        return pd.DataFrame(self.entries)


# --------------------------------------------------------------------------- #
# Dimension (lookup) tables
# --------------------------------------------------------------------------- #
def _replace_placeholder(df: pd.DataFrame, col: str) -> pd.DataFrame:
    """Replace the "-" placeholder value with 'Unknown'."""
    out = df.copy()
    out[col] = out[col].replace("-", UNKNOWN)
    return out


def clean_lookups(raw: Dict[str, pd.DataFrame], log: QualityLog) -> Dict[str, pd.DataFrame]:
    """Clean the small geography / type / mode lookup tables."""
    continent = _replace_placeholder(raw["continent"], "Continent")
    region = _replace_placeholder(raw["region"], "Region")
    country = _replace_placeholder(raw["country"], "Country")
    mode = _replace_placeholder(raw["mode"], "VisitMode")
    atype = raw["type"].copy()

    city = _replace_placeholder(raw["city"], "CityName")
    n_missing = city["CityName"].isna().sum()
    if n_missing:
        city["CityName"] = city["CityName"].fillna("Unknown City")
        log.add("City", "Missing CityName", n_missing, "Filled with 'Unknown City'")
    city["CityName"] = city["CityName"].str.strip()

    n_dup = city["CityName"].duplicated().sum()
    log.add("City", "Duplicate / spelling-variant city names (e.g. 'Jakarta', "
            "'Jakarta - Indonesia')", n_dup,
            "Kept ids (users reference them); analysis is done at Country level")

    for name, df in [("Continent", continent), ("Region", region),
                     ("Country", country), ("Mode", mode)]:
        log.add(name, "Placeholder row with value '-' (id 0)", 1, "Renamed to 'Unknown'")

    return {"continent": continent, "region": region, "country": country,
            "city": city, "mode": mode, "type": atype}


# --------------------------------------------------------------------------- #
# Users
# --------------------------------------------------------------------------- #
def clean_users(user: pd.DataFrame, lk: Dict[str, pd.DataFrame],
                log: QualityLog) -> pd.DataFrame:
    """Fix missing cities and rebuild geography from the trusted Country chain."""
    u = user.copy()

    # (3) Missing CityId
    n_city_na = u["CityId"].isna().sum()
    u["CityId"] = u["CityId"].fillna(0).astype(int)
    log.add("User", "Missing CityId", n_city_na, "Set to 0 (Unknown)")

    # (4) Rebuild Region + Continent from Country so the hierarchy is consistent
    geo = lk["country"][["CountryId", "RegionId"]].merge(
        lk["region"][["RegionId", "ContinentId"]], on="RegionId", how="left")
    u = u.merge(geo, on="CountryId", how="left", suffixes=("_orig", ""))
    n_region = (u["RegionId_orig"] != u["RegionId"]).sum()
    n_cont = (u["ContinentId_orig"] != u["ContinentId"]).sum()
    log.add("User", "RegionId contradicts CountryId", n_region,
            "Re-derived from Country -> Region")
    log.add("User", "ContinentId contradicts CountryId", n_cont,
            "Re-derived from Region -> Continent")
    u = u.drop(columns=["RegionId_orig", "ContinentId_orig"])

    # City-country disagreement is widespread in the source; flag, don't drop.
    cc = u.merge(lk["city"][["CityId", "CountryId"]], on="CityId",
                 how="left", suffixes=("", "_city"))
    u["CityCountryMismatch"] = (cc["CountryId"] != cc["CountryId_city"]).astype(int).values
    log.add("User", "User's CityId belongs to a different country than CountryId",
            u["CityCountryMismatch"].sum(),
            "Flagged; Country treated as authoritative for geography")
    return u[["UserId", "ContinentId", "RegionId", "CountryId", "CityId",
              "CityCountryMismatch"]]


# --------------------------------------------------------------------------- #
# Attractions
# --------------------------------------------------------------------------- #
def clean_items(item: pd.DataFrame, updated_item: pd.DataFrame,
                lk: Dict[str, pd.DataFrame], log: QualityLog) -> pd.DataFrame:
    """Remap attraction cities, attach type names, audit Updated_Item."""
    it = item.copy()

    # (5) Remap local city codes to real CityIds
    it["AttractionCityName"] = it["AttractionCityId"].map(
        {k: v["CityName"] for k, v in ATTRACTION_CITY_MAP.items()})
    it["AttractionCityId"] = it["AttractionCityId"].map(
        {k: v["CityId"] for k, v in ATTRACTION_CITY_MAP.items()})
    log.add("Item", "AttractionCityId 1/2/3 points to Cameroon cities in City.xlsx",
            len(it), "Remapped to Bali (3013), Malang (3156), Yogyakarta (3296)")

    it = it.merge(lk["type"], on="AttractionTypeId", how="left")
    it["AttractionAddress"] = it["AttractionAddress"].fillna(UNKNOWN).str.strip()
    it["Attraction"] = it["Attraction"].str.strip()

    # (6) Audit the "updated" catalogue
    extra = updated_item[~updated_item["AttractionId"].isin(item["AttractionId"])]
    log.add("Updated_Item", "Synthetic placeholder attractions (generic names, "
            "text type ids, 'Main Street' addresses, 0 visits)", len(extra),
            "Excluded from analytics; original 30-row Item table used")
    return it


# --------------------------------------------------------------------------- #
# Transactions
# --------------------------------------------------------------------------- #
def clean_transactions(tx: pd.DataFrame, log: QualityLog) -> pd.DataFrame:
    """Validate value ranges and engineer time features."""
    t = tx.copy()
    before = len(t)
    valid = (t["Rating"].between(1, 5) & t["VisitMonth"].between(1, 12)
             & t["VisitMode"].between(1, 5))
    t = t[valid]
    log.add("Transaction", "Out-of-range Rating / Month / VisitMode", before - len(t),
            "Dropped (0 found = clean)")

    dup = t["TransactionId"].duplicated().sum()
    t = t.drop_duplicates("TransactionId")
    log.add("Transaction", "Duplicate TransactionId", dup, "Dropped")

    # (7) Repeat visits
    key = ["UserId", "AttractionId", "VisitYear", "VisitMonth"]
    t["IsRepeatVisit"] = t.duplicated(key, keep="first").astype(int)
    log.add("Transaction", "Same user + attraction + month appears more than once",
            t["IsRepeatVisit"].sum(), "Kept (distinct ids) and flagged IsRepeatVisit")

    # Time features
    t["VisitDate"] = pd.to_datetime(dict(year=t["VisitYear"], month=t["VisitMonth"], day=1))
    t["MonthName"] = t["VisitMonth"].map(lambda m: MONTH_NAMES[m - 1])
    t["Quarter"] = "Q" + ((t["VisitMonth"] - 1) // 3 + 1).astype(str)
    t["Season"] = t["VisitMonth"].map(SEASON_MAP)
    t["IsCovidPeriod"] = (t["VisitYear"] >= 2020).astype(int)
    t["RatingBand"] = pd.cut(t["Rating"], bins=[0, 2, 3, 5],
                             labels=["Detractor (1-2)", "Neutral (3)", "Promoter (4-5)"])
    return t


# --------------------------------------------------------------------------- #
# Master (denormalised) table + engineered features
# --------------------------------------------------------------------------- #
def build_master(t: pd.DataFrame, users: pd.DataFrame, items: pd.DataFrame,
                 lk: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Join everything into one analysis-ready table and add behavioural features."""
    m = (t.merge(users, on="UserId", how="left")
          .merge(lk["continent"], on="ContinentId", how="left")
          .merge(lk["region"][["RegionId", "Region"]], on="RegionId", how="left")
          .merge(lk["country"][["CountryId", "Country"]], on="CountryId", how="left")
          .merge(lk["city"][["CityId", "CityName"]].rename(columns={"CityName": "UserCity"}),
                 on="CityId", how="left")
          .merge(lk["mode"].rename(columns={"VisitModeId": "VisitMode",
                                             "VisitMode": "VisitModeName"}),
                 on="VisitMode", how="left")
          .merge(items[["AttractionId", "Attraction", "AttractionType", "AttractionTypeId",
                        "AttractionCityName"]], on="AttractionId", how="left"))

    # Behavioural features (used by the ML models and segmentation)
    g_user = m.groupby("UserId")
    m["UserVisitCount"] = g_user["TransactionId"].transform("count")
    m["UserAvgRating"] = g_user["Rating"].transform("mean").round(3)
    g_attr = m.groupby("AttractionId")
    m["AttractionVisitCount"] = g_attr["TransactionId"].transform("count")
    m["AttractionAvgRating"] = g_attr["Rating"].transform("mean").round(3)
    m["UserSegment"] = np.select(
        [m["UserVisitCount"] == 1, m["UserVisitCount"] <= 3],
        ["One-time", "Occasional (2-3)"], default="Loyal (4+)")
    return m


# --------------------------------------------------------------------------- #
# Orchestrator
# --------------------------------------------------------------------------- #
def run_pipeline(raw: Dict[str, pd.DataFrame]) -> Dict[str, pd.DataFrame]:
    """Run the full cleaning pipeline.

    Returns a dict with cleaned dimension tables, the clean fact table,
    the denormalised ``master`` table and the ``quality_log``.
    """
    log = QualityLog()
    lk = clean_lookups(raw, log)
    users = clean_users(raw["user"], lk, log)
    items = clean_items(raw["item"], raw["updated_item"], lk, log)
    tx = clean_transactions(raw["transaction"], log)
    master = build_master(tx, users, items, lk)
    return {**lk, "user": users, "item": items, "transaction": tx,
            "master": master, "quality_log": log.to_frame()}

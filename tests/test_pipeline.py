"""
Unit tests for the core pipeline.   Run:  pytest -q

They guard the things that would silently corrupt the analysis if broken:
cleaning rules, SQL safety, query library parsing, KPIs and model leakage.
"""
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.append(str(Path(__file__).resolve().parents[1]))

from src.analytics import Filters, apply_filters, net_satisfaction   # noqa: E402
from src.database import run_readonly_query, validate_sql            # noqa: E402
from src.ml_models import FeatureBuilder                             # noqa: E402
from src.preprocessing import QualityLog, clean_transactions         # noqa: E402
from src.sql_library import parse_sql_file                           # noqa: E402


# ------------------------------------------------------------------ preprocessing
def test_clean_transactions_flags_repeats_and_drops_invalid():
    tx = pd.DataFrame({"TransactionId": [1, 2, 3, 4], "UserId": [7, 7, 8, 9],
                       "VisitYear": [2016] * 4, "VisitMonth": [5, 5, 13, 1],
                       "VisitMode": [2, 2, 2, 3], "AttractionId": [640] * 4,
                       "Rating": [5, 4, 3, 9]})
    out = clean_transactions(tx, QualityLog())
    assert len(out) == 2                         # month 13 and rating 9 removed
    assert out["IsRepeatVisit"].tolist() == [0, 1]
    assert set(out["Season"]) == {"Dry Season"}


# ------------------------------------------------------------------ SQL safety
@pytest.mark.parametrize("sql", ["DELETE FROM fact_visit", "DROP TABLE dim_user",
                                 "SELECT 1; DROP TABLE x", "UPDATE fact_visit SET Rating=1",
                                 "PRAGMA writable_schema=1"])
def test_playground_blocks_writes(sql):
    ok, _ = validate_sql(sql)
    assert not ok


def test_playground_allows_select_and_cte():
    assert validate_sql("SELECT * FROM fact_visit")[0]
    assert validate_sql("WITH a AS (SELECT 1 AS x) SELECT x FROM a")[0]


# ------------------------------------------------------------------ warehouse + library
def test_headline_numbers_match_source():
    k = run_readonly_query("SELECT COUNT(*) n, COUNT(DISTINCT UserId) u FROM fact_visit").iloc[0]
    assert (k["n"], k["u"]) == (52930, 33530)


def test_quality_gate_returns_zero():
    for sql in ["SELECT COUNT(*) FROM fact_visit WHERE Rating NOT BETWEEN 1 AND 5",
                "SELECT COUNT(*) FROM dim_attraction a JOIN dim_city c "
                "ON c.CityId = a.AttractionCityId WHERE c.CountryId <> 101"]:
        assert run_readonly_query(sql).iloc[0, 0] == 0


def test_every_library_query_runs_and_is_annotated():
    qs = parse_sql_file()
    assert len(qs) >= 20
    for q in qs:
        assert q.insight and q.why and q.action, q.id
        assert not run_readonly_query(q.sql).empty, q.id


# ------------------------------------------------------------------ analytics
def test_net_satisfaction():
    assert net_satisfaction(pd.Series([5, 5, 1, 3])) == pytest.approx(25.0)


def test_filters_empty_means_all():
    df = pd.DataFrame({"VisitYear": [2015, 2020], "Continent": ["Asia", "Europe"],
                       "VisitModeName": ["Solo", "Family"], "AttractionCityName": ["Bali", "Bali"],
                       "AttractionType": ["Beaches", "Spas"]})
    assert len(apply_filters(df, Filters())) == 2
    assert len(apply_filters(df, Filters(continents=["Asia"]))) == 1


# ------------------------------------------------------------------ ML leakage guard
def test_feature_builder_uses_train_only():
    train = pd.DataFrame({"AttractionId": [1, 1], "AttractionTypeId": [1, 1],
                          "CountryId": [1, 1], "Rating": [5, 5]})
    fb = FeatureBuilder(smoothing=0).fit(train)
    # Attraction 2 is unseen in training -> must not get a learned value
    assert 2 not in fb.maps["AttrMeanRating"].index

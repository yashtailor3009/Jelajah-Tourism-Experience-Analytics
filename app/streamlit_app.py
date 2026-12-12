"""
streamlit_app.py
----------------
Entry point of the Jelajah Tourism Experience Analytics app.

    streamlit run app/streamlit_app.py

Layout
    Sidebar : logo, page navigation, global filters (apply to dashboard pages)
    Main    : the selected page, rendered by a module in app/views/

Each page module exposes ``render(df, full)`` where ``df`` is the filtered
master table and ``full`` is the unfiltered one (for "vs overall" benchmarks).
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "app"):                        # make `src` and `app` importable
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import streamlit as st                                # noqa: E402

st.set_page_config(page_title="Jelajah | Tourism Experience Analytics",
                   page_icon=str(ROOT / "assets" / "favicon.png"), layout="wide",
                   initial_sidebar_state="expanded")

import ui                                             # noqa: E402
from data import ensure_artifacts, load_master       # noqa: E402
from src.analytics import Filters, apply_filters      # noqa: E402
from views import (attractions, data_quality, geography, overview,  # noqa: E402
                   predict, recommend, seasonality, sql_insights,
                   sql_playground, travellers)

# Page registry: label -> (module, uses_filters)
PAGES = {
    "Overview": (overview, True),
    "Source markets": (geography, True),
    "Attractions": (attractions, True),
    "Travellers": (travellers, True),
    "Seasonality & trends": (seasonality, True),
    "SQL insights": (sql_insights, False),
    "SQL playground": (sql_playground, False),
    "Predict a visit": (predict, False),
    "Recommendations": (recommend, False),
    "Data quality": (data_quality, False),
}


def sidebar(full) -> tuple[str, Filters]:
    """Draw navigation + filters and return the chosen page and filter state."""
    with st.sidebar:
        st.image(str(ROOT / "assets" / "logo_full_dark.png"), width="stretch")
        page = st.radio("Navigate", list(PAGES), label_visibility="collapsed")
        st.divider()
        f = Filters()
        if PAGES[page][1]:
            st.markdown("**Filters**")
            ymin, ymax = int(full["VisitYear"].min()), int(full["VisitYear"].max())
            f.years = st.slider("Visit year", ymin, ymax, (ymin, ymax))
            f.continents = st.multiselect(
                "Traveller continent",
                sorted(c for c in full["Continent"].unique() if c != "Unknown"))
            f.modes = st.multiselect("Travel party", ["Couples", "Family", "Friends",
                                                      "Solo", "Business"])
            f.cities = st.multiselect("Destination", ["Bali", "Yogyakarta", "Malang"])
            f.types = st.multiselect("Attraction type", sorted(full["AttractionType"].unique()))
            st.caption("Leave a filter empty to include everything.")
        else:
            st.caption("Filters apply to the five dashboard pages.")
        st.divider()
        st.caption("Data: 52,930 reviews from 33,530 travellers across 30 attractions, 2013-2022")
    return page, f


def main() -> None:
    ui.inject_css()
    ensure_artifacts()
    full = load_master()
    page, filters = sidebar(full)
    df = apply_filters(full, filters)
    module, uses_filters = PAGES[page]
    if uses_filters and df.empty:
        st.warning("No visits match these filters. Try widening the selection.")
        return
    module.render(df, full)
    ui.footer()


if __name__ == "__main__":
    main()

"""Attractions: portfolio matrix, category performance and a single-attraction deep dive."""
import plotly.express as px
import streamlit as st

import ui
from src import charts
from src.analytics import group_summary, kpis
from src.config import BRAND


def render(df, full):
    ui.page_header("Attraction performance", "Which experiences delight, and which disappoint")
    summ = group_summary(df, ["Attraction", "AttractionType", "AttractionCityName"])
    st.plotly_chart(charts.attraction_matrix(summ), width="stretch")

    ui.insight("Same island, opposite experiences: Waterbom vs Kuta",
               "Waterbom Bali: 6,429 visits, 4.65 rating, 1.3% detractors. Kuta Beach: 2,765 visits, "
               "3.42 rating, 23.1% detractors, the worst in the portfolio.",
               "Waterbom is ticketed and operator-managed (capacity limits, lifeguards, cleaning crews). "
               "Kuta is a free public beach: crowds, hawkers and seasonal plastic wash-ups make the "
               "experience depend on the day.",
               "Kuta needs a clean-up and crowd plan, not more marketing. Recommend Nusa Dua (4.28, "
               "3.8% detractors) to beach-seekers instead.")

    tab1, tab2, tab3 = st.tabs(["By category", "By destination", "Attraction deep dive"])
    avg = full["Rating"].mean()
    with tab1:
        types = group_summary(df, "AttractionType")
        c1, c2 = st.columns(2)
        c1.plotly_chart(charts.hbar(types, "Avg Rating", "AttractionType",
                                    "Managed experiences outscore open public spaces",
                                    "Average rating by category (red = below overall average)",
                                    ref=avg, height=520, xrange=[3.3, 4.9]),
                        width="stretch")
        c2.plotly_chart(charts.hbar(types, "Visits", "AttractionType", "Where the volume goes",
                                    "Visits by category", fmt="{:,.0f}", color_by_ref=False,
                                    height=520), width="stretch")
        ui.insight("Beaches: high traffic, low satisfaction",
                   "Beaches are the 2nd-largest category (10,917 visits) but rate only 3.85, with "
                   "12% detractors. Historic Sites are the lowest at 3.54.",
                   "Beaches are unmanaged; Yogyakarta Palace disappoints visitors who arrive without "
                   "a guide or context and find a working palace with limited access.",
                   "Partner with beach clubs for managed zones; add audio guides and storytelling "
                   "at heritage sites.")
    with tab2:
        cities = group_summary(df, "AttractionCityName")
        c = st.columns(len(cities))
        for col, (_, r) in zip(c, cities.iterrows()):
            ui.kpi(col, r["AttractionCityName"], f'{r["Avg Rating"]:.2f} ★',
                   f'{r["Visits"]:,} visits ({r["Share %"]:.1f}%), {r["Detractor %"]:.1f}% detractors')
        fig = px.box(df, x="AttractionCityName", y="Rating", color="AttractionCityName",
                     color_discrete_sequence=[BRAND["lagoon"], BRAND["marigold"], BRAND["terrace"]])
        st.write("")
        ui.insight("Malang is the hidden gem",
                   "Malang has 1.6% of visits but the highest rating (4.37); Mount Semeru (4.70) and "
                   "Bromo (4.61) are the two best-rated attractions with real volume.",
                   "Getting there takes a domestic flight or a long drive, and it gets little "
                   "international marketing. The low crowds are part of why people love it.",
                   "Market a 'Bali + Bromo' 3-day extension to adventurous couples and friend groups.")
    with tab3:
        name = st.selectbox("Choose an attraction", summ.sort_values("Visits", ascending=False)["Attraction"])
        a = df[df["Attraction"] == name]
        k = kpis(a)
        c = st.columns(4)
        ui.kpi(c[0], "Visits", f'{k["visits"]:,}')
        ui.kpi(c[1], "Average rating", f'{k["avg_rating"]:.2f} ★', f'overall {avg:.2f}')
        ui.kpi(c[2], "Detractors (1-2★)", f'{k["detractors"]:.1f}%')
        ui.kpi(c[3], "Top travel party", a["VisitModeName"].value_counts().idxmax())
        c1, c2 = st.columns(2)
        with c1:
            st.plotly_chart(charts.rating_distribution(a).update_layout(
                title_text=f"<b>Rating mix: {name}</b>"), width="stretch")
        with c2:
            src = group_summary(a, "Country").head(8)
            st.plotly_chart(charts.hbar(src, "Visits", "Country", "Top source countries",
                                        fmt="{:,.0f}", color_by_ref=False, height=380),
                            width="stretch")

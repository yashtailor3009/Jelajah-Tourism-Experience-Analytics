"""Travellers: travel party, segments, breadth of visits and co-visit patterns."""
import plotly.graph_objects as go
import streamlit as st

import ui
from src import charts
from src.analytics import co_visit_matrix, group_summary, mode_mix, user_segments
from src.config import BRAND


def render(df, full):
    ui.page_header("Traveller behaviour", "Who travels with whom, how often, and what they combine")
    c1, c2 = st.columns([1, 1.25])
    c1.plotly_chart(charts.mode_donut(df), width="stretch")
    modes = group_summary(df, "VisitModeName")
    c2.plotly_chart(charts.hbar(modes, "Avg Rating", "VisitModeName",
                                "Business travellers are happiest, solo travellers least",
                                "Average rating by travel party", ref=full["Rating"].mean(),
                                height=400, xrange=[3.9, 4.45]), width="stretch")
    ui.insight("Couples are the core; solo travellers are underserved",
               "Couples make up 41% of visits. Solo travellers (8.5%) give the lowest rating (4.09); "
               "business travellers (1.2%) the highest (4.31).",
               "Bali is a honeymoon destination. Solo travellers bear the full cost and logistics alone "
               "and are more exposed to touts; business visitors do short, often hosted, curated outings.",
               "Couples packages stay the core product. Launch small-group 'solo social' tours to lift "
               "the weakest segment.")

    st.plotly_chart(charts.stacked_share(mode_mix(df, "AttractionType"),
                                         "Water parks are a family product; nature sites belong to couples",
                                         "Travel-party mix within each attraction category"),
                    width="stretch")

    seg = user_segments(df)
    c1, c2 = st.columns(2)
    with c1:
        fig = go.Figure()
        fig.add_bar(x=seg["Segment"], y=seg["% Travellers"], name="% of travellers",
                    marker_color="#9FD3CC", text=seg["% Travellers"].map("{:.1f}%".format),
                    textposition="outside")
        fig.add_bar(x=seg["Segment"], y=seg["% Visits"], name="% of visits",
                    marker_color=BRAND["lagoon"], text=seg["% Visits"].map("{:.1f}%".format),
                    textposition="outside")
        fig.update_yaxes(range=[0, 85], ticksuffix="%")
        st.plotly_chart(charts.style(fig, "A small loyal core punches above its weight",
                                     "Share of travellers vs share of visits by segment", height=400),
                        width="stretch")
    with c2:
        breadth = (df.groupby("UserId")["AttractionId"].nunique().clip(upper=5)
                     .value_counts(normalize=True).sort_index() * 100)
        labels = [f"{i}" if i < 5 else "5+" for i in breadth.index]
        fig = go.Figure(go.Bar(x=labels, y=breadth.values, marker_color=[BRAND["lava"]] +
                               [BRAND["lagoon"]] * (len(breadth) - 1),
                               text=[f"{v:.1f}%" for v in breadth.values], textposition="outside"))
        fig.update_xaxes(title="Distinct attractions reviewed")
        fig.update_yaxes(range=[0, 90], ticksuffix="%")
        st.plotly_chart(charts.style(fig, "Three in four travellers stop at one attraction",
                                     "% of travellers by number of distinct attractions",
                                     height=400, legend=False), width="stretch")
    ui.insight("Cross-selling is the biggest untapped lever",
               "76% of travellers reviewed only one attraction. Loyal travellers (4+ visits) are 5.6% "
               "of people but 19.5% of visits.",
               "Itineraries are short and built around a single icon; nothing prompts the next stop.",
               "Recommend a next attraction at the point of visit; a loyalty scheme for the top 5.6% "
               "protects a fifth of volume.")

    st.plotly_chart(charts.covisit_heatmap(co_visit_matrix(df)), width="stretch")
    ui.insight("The Ubud Nature Loop sells itself",
               "Monkey Forest + Tegalalang Rice Terrace is the strongest pair (2,210 shared travellers), "
               "then Monkey Forest + Waterbom and + Tegenungan Waterfall.",
               "Monkey Forest, Tegalalang and Tegenungan are all within about 20 minutes of Ubud.",
               "Bundle them into one ticket with transport; promote the bundle at Monkey Forest's exit.")

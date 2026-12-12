"""Source markets: where travellers come from and how satisfied each market is."""
import plotly.express as px
import streamlit as st

import ui
from src import charts
from src.analytics import group_summary, mode_mix
from src.config import BRAND


def render(df, full):
    ui.page_header("Source markets", "Who our travellers are and where they come from")
    metric = st.radio("Colour map by", ["Visits", "Avg Rating"], horizontal=True)
    countries = group_summary(df[df["Country"] != "Unknown"], "Country")
    st.plotly_chart(charts.world_map(countries, metric), width="stretch")

    c1, c2 = st.columns(2)
    with c1:
        tree = group_summary(df[df["Continent"] != "Unknown"], ["Continent", "Region"])
        fig = px.treemap(tree, path=["Continent", "Region"], values="Visits", color="Avg Rating",
                         color_continuous_scale=[BRAND["lava"], "#F6E7C8", BRAND["lagoon"]],
                         color_continuous_midpoint=full["Rating"].mean())
        fig.update_traces(texttemplate="<b>%{label}</b><br>%{value:,} visits")
        st.plotly_chart(charts.style(fig, "Continent and region mix",
                                     "Size = visits, colour = rating (teal = above average)",
                                     height=460, legend=False), width="stretch")
    with c2:
        top = countries.head(12)
        st.plotly_chart(charts.hbar(top, "Avg Rating", "Country",
                                    "Top 12 markets by volume, ranked by rating",
                                    "Red bars rate below the overall average",
                                    ref=full["Rating"].mean(), ref_label="overall avg",
                                    height=460, xrange=[3.7, 4.4]), width="stretch")

    mix = mode_mix(df[df["Continent"] != "Unknown"], "Continent")
    st.plotly_chart(charts.stacked_share(mix, "Each continent travels differently",
                                         "Share of each continent's visits by travel party"),
                    width="stretch")

    ui.insight("Australia is the anchor market, Europe the toughest critic",
               "Australia supplies 25% of visits at an above-average 4.22. Europe gives 25% of visits "
               "but the lowest rating of any major continent (4.10); the Netherlands (3.91) and "
               "Poland (3.97) are the least satisfied large markets.",
               "Australians are short-haul repeat visitors who know Bali. Europeans travel long-haul "
               "on bigger budgets, mostly as couples (51%), with high expectations that crowded "
               "sites do not meet.",
               "Loyalty and family offers for Australia (39% family, timed to school holidays); "
               "premium, low-crowd couples itineraries for Europe.")
    ui.insight("Domestic travellers are the happiest and most resilient",
               "Indonesian travellers rate 4.27 (highest of the top 10 markets) and travel as families "
               "more often (34% vs 28%).",
               "They know the culture and prices, and travel outside the international peak.",
               "Build domestic family bundles: a demand base that kept travelling when borders closed.")
    with st.expander("Country table"):
        st.dataframe(countries.round(2), width="stretch", hide_index=True)

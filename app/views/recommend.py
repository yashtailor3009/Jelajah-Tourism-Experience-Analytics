"""Recommendations: hybrid recommender for existing and brand-new travellers."""
import streamlit as st

import ui
from data import load_models


def _show(recs):
    for _, r in recs.iterrows():
        c1, c2, c3 = st.columns([0.5, 3, 1.2])
        c1.markdown(f"### {r['Rank']}")
        c2.markdown(f"**{r['Attraction']}**  \n"
                    f"<span class='pill'>{r['Type']}</span><span class='pill'>{r['City']}</span>  \n"
                    f"<span style='color:#5B6B7A'>{r['Why']}</span>", unsafe_allow_html=True)
        c3.metric("Expected rating", f"{r['Expected Rating']:.2f} ★")
        st.divider()


def render(df, full):
    ui.page_header("Attraction recommendations",
                   "Hybrid engine: collaborative filtering + content similarity + quality")
    m = load_models()
    rec = m["rec"]
    rm = m["metrics"]["recommender"]
    tab1, tab2 = st.tabs(["New traveller (profile)", "Existing traveller (history)"])
    with tab1:
        c = st.columns(3)
        continent = c[0].selectbox("Where are you from?", ["Europe", "Asia", "Australia & Oceania",
                                                            "America", "Africa"])
        mode = c[1].selectbox("Who are you travelling with?", ["Couples", "Family", "Friends",
                                                               "Solo", "Business"])
        types = ["Any"] + sorted(full["AttractionType"].unique())
        atype = c[2].selectbox("Interested in", types)
        recs = rec.recommend_for_profile(continent, mode, atype, n=5)
        if recs.empty:
            st.info("Not enough reviews from similar travellers for this category. Try 'Any'.")
        else:
            _show(recs)
    with tab2:
        multi = full.groupby("UserId")["AttractionId"].nunique()
        sample = multi[multi >= 2].index[:300].tolist()
        uid = st.selectbox("Traveller ID (travellers with 2+ attractions shown)", sample)
        hist = (full[full.UserId == uid][["Attraction", "VisitYear", "VisitModeName", "Rating"]]
                .rename(columns={"VisitModeName": "Party"}))
        st.markdown("**Visit history**")
        st.dataframe(hist, hide_index=True, width="stretch")
        st.markdown("**Recommended next**")
        _show(rec.recommend_for_user(uid, n=5))
    lift = 100 * (rm["HitRate@3"] / rm["Popularity_HitRate@3"] - 1)
    ui.insight("Does the recommender work?",
               f"In a leave-one-out test, the attraction a traveller actually visited next appears in our "
               f"top 3 {100*rm['HitRate@3']:.1f}% of the time, versus {100*rm['Popularity_HitRate@3']:.1f}% "
               f"for 'just recommend the most popular' ({lift:.0f}% lift).",
               "Co-visit patterns carry real signal (the Ubud cluster, temple pairs). Content and "
               "quality terms help the 76% of travellers with a single review (the cold-start problem).",
               "Show the top 3 at booking and at attraction exits; feature hidden gems to spread demand.")

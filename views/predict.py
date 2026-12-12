"""Predict a visit: rating regression + visit-mode classification."""
import plotly.graph_objects as go
import streamlit as st

import ui
from data import load_models, load_table
from src import charts
from src.config import MODE_COLORS, MONTH_NAMES
from src.ml_models import make_input_row, predict_mode_proba, predict_rating

MODE_IDS = {"Business": 1, "Couples": 2, "Family": 3, "Friends": 4, "Solo": 5}


def _inputs():
    """Traveller + trip form. Returns the raw feature row and chosen mode."""
    countries = load_table("dim_country")
    regions = load_table("dim_region")
    items = load_table("dim_attraction").sort_values("Attraction")
    c = st.columns(4)
    country = c[0].selectbox("Home country", sorted(countries.loc[countries.CountryId > 0, "Country"]),
                             index=sorted(countries.loc[countries.CountryId > 0, "Country"]).index("Australia"))
    names = items["Attraction"].tolist()
    attraction = c[1].selectbox("Attraction", names,
                                index=names.index("Sacred Monkey Forest Sanctuary"))
    month = c[2].selectbox("Month", MONTH_NAMES, index=8)
    mode = c[3].selectbox("Travel party (for rating)", list(MODE_IDS), index=1)
    crow = countries[countries.Country == country].iloc[0]
    rrow = regions[regions.RegionId == crow.RegionId].iloc[0]
    irow = items[items.Attraction == attraction].iloc[0]
    prior = st.slider("Previous visits by this traveller", 0, 10, 0)
    row = make_input_row(int(rrow.ContinentId), int(crow.RegionId), int(crow.CountryId),
                         int(irow.AttractionId), int(irow.AttractionTypeId), 2019,
                         MONTH_NAMES.index(month) + 1, prior)
    return row, mode, attraction


def render(df, full):
    ui.page_header("Predict a visit",
                   "Machine-learning models trained on 42,000 reviews and tested on 10,600 unseen ones")
    m = load_models()
    row, mode, attraction = _inputs()

    rating = predict_rating(m["reg"], row, MODE_IDS[mode])
    proba = predict_mode_proba(m["clf"], row)
    c1, c2 = st.columns(2)
    with c1:
        fig = go.Figure(go.Indicator(
            mode="gauge+number", value=rating, number={"suffix": " ★", "valueformat": ".2f"},
            gauge={"axis": {"range": [1, 5]}, "bar": {"color": "#0B7A75"},
                   "steps": [{"range": [1, 3], "color": "#F9D9CF"},
                             {"range": [3, 4], "color": "#F6E7C8"},
                             {"range": [4, 5], "color": "#D4ECE9"}],
                   "threshold": {"line": {"color": "#13293D", "width": 3},
                                 "value": full["Rating"].mean()}}))
        st.plotly_chart(charts.style(fig, "Expected rating",
                                     f"{mode} trip to {attraction}. Black line = overall average.",
                                     height=330, legend=False), width="stretch")
        verdict = ("likely delighted" if rating >= 4.3 else "likely satisfied" if rating >= 3.9
                   else "at risk of disappointment")
        st.markdown(f"This traveller is **{verdict}**." + (
            " Consider proactive service: best-time-to-visit tips, a guide, or an alternative "
            "attraction." if rating < 3.9 else ""))
    with c2:
        fig = go.Figure(go.Bar(x=proba.values * 100, y=proba.index, orientation="h",
                               marker_color=[MODE_COLORS[i] for i in proba.index],
                               text=[f"{v:.0%}" for v in proba.values], textposition="outside"))
        fig.update_yaxes(autorange="reversed")
        fig.update_xaxes(range=[0, max(proba.values) * 130], ticksuffix="%")
        st.plotly_chart(charts.style(fig, "Most likely travel party",
                                     "Predicted from home country, attraction and month",
                                     height=330, legend=False), width="stretch")
        st.markdown(f"Target this visitor with **{proba.index[0]}** offers first, "
                    f"with **{proba.index[1]}** as a fallback.")

    st.subheader("How good are the models?")
    r, c = m["metrics"]["regression"], m["metrics"]["classification"]
    k = st.columns(4)
    ui.kpi(k[0], "Rating MAE", f'{r["MAE"]:.3f}', f'baseline {r["Baseline_MAE"]:.3f} '
           f'({100*(1-r["MAE"]/r["Baseline_MAE"]):.1f}% better)')
    ui.kpi(k[1], "Rating R²", f'{r["R2"]:.3f}', "share of rating variance explained")
    ui.kpi(k[2], "Travel party: top-2 hit", f'{100*c["Top2_Accuracy"]:.1f}%',
           "true party in the top two guesses")
    ui.kpi(k[3], "Travel party macro-F1", f'{c["Macro_F1"]:.3f}',
           f'baseline {c["Baseline_Macro_F1"]:.3f} (always "Couples")')
    st.write("")
    ui.insight("What the models can and cannot do",
               f"Ratings are predicted {100*(1-r['MAE']/r['Baseline_MAE']):.0f}% more accurately than "
               "by guessing the average, but most rating variance (R² 0.13) stays unexplained. Travel "
               "party is hard to pin down from profile data alone (top-2 accuracy 63%).",
               "A rating depends on things not in the data: weather that day, crowds, guide quality, "
               "personal mood. The same Australian visits Bali both with family and as a couple, so "
               "geography only shifts the odds. The models are deliberately leakage-free (all "
               "aggregates learned on training data only), so scores are honest, not inflated.",
               "Use the rating model to rank risk (which attraction-market pairs need attention) and the "
               "party model to order offers. To improve them, collect party type and trip length at "
               "booking and add weather and crowd data.")

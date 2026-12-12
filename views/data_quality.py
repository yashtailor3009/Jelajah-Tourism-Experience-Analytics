"""Data quality: pipeline, issues found and fixes applied."""
import streamlit as st

import ui
from data import load_table


def render(df, full):
    ui.page_header("Data quality and preprocessing",
                   "Every issue found during profiling, and exactly how it was handled")
    st.markdown("""
**Pipeline:** `10 raw Excel files` → `src/preprocessing.py` (clean, validate, engineer features)
→ `CSV star schema` (Power BI) + `SQLite warehouse` (SQL and this app) → `ML models`.
""")
    log = load_table("data_quality_log")
    st.dataframe(log, hide_index=True, width="stretch")
    ui.insight("The two fixes that change the analysis",
               "Item.AttractionCityId 1/2/3 pointed to cities in Cameroon (City 1 = Douala); "
               "Updated_Item.xlsx added 1,668 attractions that never appear in any transaction.",
               "The attraction table used local city codes rather than the master City keys; the "
               "extra rows are synthetic placeholders ('Main Street, -, -', text type ids such as 'Museum').",
               "Remapped to Bali / Malang / Yogyakarta (all addresses confirm Indonesia) and excluded the "
               "placeholders. Without these fixes every destination-level insight would be wrong.")
    st.markdown("**Engineered features**")
    st.markdown("""
| Feature | Definition | Used for |
|---|---|---|
| `Season` | Dry (Apr-Oct) / Wet (Nov-Mar), Indonesian climate | seasonality insights |
| `Quarter`, `VisitDate` | from year + month | time series, Power BI date table |
| `IsRepeatVisit` | same user + attraction + month seen before | behaviour analysis |
| `IsCovidPeriod` | year ≥ 2020 | trend segmentation |
| `RatingBand` | Detractor 1-2 / Neutral 3 / Promoter 4-5 | net satisfaction KPI |
| `UserVisitCount`, `UserSegment` | visits per traveller → One-time / Occasional / Loyal | segmentation |
| `UserPriorVisits` | visits *before* the current one | ML (no look-ahead) |
| `AttrMeanRating` etc. | smoothed target encodings, fit on train only | ML (no leakage) |
""")

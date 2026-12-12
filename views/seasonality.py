"""Seasonality & trends: calendar patterns and long-term trajectory."""
import streamlit as st

import ui
from src import charts
from src.analytics import group_summary, monthly_profile


def render(df, full):
    ui.page_header("Seasonality and trends", "When people travel, and when they enjoy it most")
    st.plotly_chart(charts.monthly_pattern(monthly_profile(df)), width="stretch")
    ui.insight("September-October is the golden window",
               "August is the busiest month (5,026 visits) but September-October rate best (4.22-4.23). "
               "December rates worst (4.07) despite high volume.",
               "September-October is still dry but past the European summer peak. December combines "
               "monsoon rain with Christmas/New Year crowds and peak prices. Most attractions are outdoors.",
               "Promote the shoulder season with pricing; in December push weather-proof attractions "
               "(museums, spas, ballet) and set expectations with rain plans.")

    c1, c2 = st.columns([1.5, 1])
    c1.plotly_chart(charts.year_month_heatmap(df), width="stretch")
    seasons = group_summary(df, "Season")
    with c2:
        st.write("")
        for _, r in seasons.iterrows():
            ui.kpi(st, r["Season"], f'{r["Avg Rating"]:.2f} ★',
                   f'{r["Visits"]:,} visits ({r["Share %"]:.1f}%), {r["Detractor %"]:.1f}% detractors')
            st.write("")
    st.plotly_chart(charts.yearly_trend(df), width="stretch")
    ui.insight("Growth, shocks and a satisfaction warning",
               "Visits rose 330% from 2013 to the 2016 peak, fell 26% in 2017, kept falling to 2019, "
               "then collapsed 91% in 2020. Ratings were lowest (4.07) during the busiest years.",
               "Mt Agung's eruption closed Bali airport (Nov 2017), the Lombok earthquakes hit in 2018, "
               "and COVID-19 closed borders from 2020 to 2022. Lower ratings at peak volume point to "
               "over-tourism. The high 2020-22 ratings come from small, uncrowded samples (n < 600).",
               "Build a crisis playbook that pivots to domestic demand, and treat crowding as a "
               "satisfaction risk.")

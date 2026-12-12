"""Overview page: headline KPIs, the big story, and the five things to know."""
import streamlit as st

import ui
from src import charts
from src.analytics import kpis


def _delta(cur: float, base: float, fmt: str = "{:+.2f}") -> str:
    """Coloured 'vs overall' note for a KPI tile."""
    d = cur - base
    cls = "good" if d >= 0 else "bad"
    return f'<span class="{cls}">{fmt.format(d)}</span> vs all data'


def render(df, full):
    k, base = kpis(df), kpis(full)
    ui.hero(f'Indonesia\'s attractions, read through <span class="num">{k["visits"]:,}</span> '
            f'traveller reviews',
            "Who visits, where they go, how they rate it, and what the business should do next. "
            "Use the filters on the left; every number on the dashboard pages updates.")

    c = st.columns(5)
    ui.kpi(c[0], "Visits", f'{k["visits"]:,}', f'{100*k["visits"]/base["visits"]:.0f}% of all data')
    ui.kpi(c[1], "Travellers", f'{k["travellers"]:,}',
           f'{k["visits"]/max(k["travellers"],1):.2f} visits each')
    ui.kpi(c[2], "Average rating", f'{k["avg_rating"]:.2f} ★', _delta(k["avg_rating"], base["avg_rating"]))
    ui.kpi(c[3], "Net satisfaction", f'{k["nss"]:+.0f}',
           _delta(k["nss"], base["nss"], "{:+.1f}") + "<br>% 4-5★ minus % 1-2★")
    ui.kpi(c[4], "Most visited", k["top_attraction"], f'{k["attractions"]} attractions in view', small=True)
    st.write("")

    left, right = st.columns([1.6, 1])
    with left:
        st.plotly_chart(charts.yearly_trend(df), width="stretch")
    with right:
        st.plotly_chart(charts.rating_distribution(df), width="stretch")

    st.subheader("Five things every stakeholder should know")
    st.caption("Insights below describe the full 2013-2022 dataset; charts above follow your filters.")
    ui.insight("1. Demand is dangerously concentrated",
               "Three attractions (10% of the portfolio) take 48% of all visits; Sacred Monkey "
               "Forest alone takes 25%. Bali takes 85%.",
               "All top attractions sit in Bali's resort belt (Ubud, Kuta, Seminyak), next to the "
               "only major international airport.",
               "Use recommendations and bundles to move demand to high-rated, under-visited sites "
               "(Malang, Yogyakarta). This reduces crowding and closure risk.")
    ui.insight("2. Crowds cost satisfaction",
               "The 2016-2018 volume peak coincides with the lowest ratings (4.07); September-October "
               "rate highest; Kuta Beach has 23% detractors.",
               "Over-tourism: queues, litter and hawkers at uncontrolled public sites grow with volume.",
               "Make capacity management (timed entry, crowd alerts) part of every growth plan.")
    ui.insight("3. Managed experiences win",
               "Waterbom Bali holds 4.57-4.70 every year with 1.3% detractors; spas, caves and guided "
               "parks top the charts. Free public beaches trail at 3.85.",
               "Operators control cleanliness, staffing and capacity, so the experience is consistent.",
               "Benchmark public sites against Waterbom's playbook; add guided options at heritage sites.")
    ui.insight("4. Most travellers see only one attraction",
               "76% of travellers reviewed a single attraction; 68% visited only once.",
               "Short trips anchored on one icon, with no joined-up 'next stop' prompt.",
               "Cross-sell is the largest growth lever: the Ubud Nature Loop (Monkey Forest, "
               "Tegalalang, Tegenungan) is a ready-made bundle.")
    ui.insight("5. Market mix needs de-risking",
               "Australia is 25% of visits; domestic tourists are only 9% but the happiest (4.27).",
               "Cheap short-haul flights from Australia; domestic travellers know what to expect.",
               "Grow domestic and regional demand as a hedge, after the 91% collapse in 2020 showed "
               "the cost of dependence on international arrivals.")

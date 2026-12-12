"""SQL playground: write and run read-only SQL against the live warehouse."""
import time

import streamlit as st

import ui
from src import charts
from src.database import list_tables, run_readonly_query

EXAMPLES = {
    "Top 10 attractions by rating (min. 100 visits)": """SELECT Attraction, AttractionCityName AS city,
       COUNT(*) AS visits, ROUND(AVG(Rating), 2) AS avg_rating
FROM vw_visit
GROUP BY Attraction
HAVING COUNT(*) >= 100
ORDER BY avg_rating DESC
LIMIT 10""",
    "Monthly visits for one year (window function)": """SELECT VisitMonth, COUNT(*) AS visits,
       SUM(COUNT(*)) OVER (ORDER BY VisitMonth) AS running_total
FROM fact_visit
WHERE VisitYear = 2016
GROUP BY VisitMonth
ORDER BY VisitMonth""",
    "Travel party by attraction type": """SELECT AttractionType, VisitMode, COUNT(*) AS visits
FROM vw_visit
GROUP BY AttractionType, VisitMode
ORDER BY AttractionType, visits DESC""",
    "Detractor rate by country (min. 300 visits)": """SELECT Country, COUNT(*) AS visits,
       ROUND(100.0 * SUM(Rating <= 2) / COUNT(*), 1) AS detractor_pct
FROM vw_visit
GROUP BY Country
HAVING COUNT(*) >= 300
ORDER BY detractor_pct DESC""",
    "Raw join without the view": """SELECT c.Country, a.Attraction, f.Rating, m.VisitMode
FROM fact_visit f
JOIN dim_user u        ON u.UserId = f.UserId
JOIN dim_country c     ON c.CountryId = u.CountryId
JOIN dim_attraction a  ON a.AttractionId = f.AttractionId
JOIN dim_visit_mode m  ON m.VisitModeId = f.VisitMode
LIMIT 50""",
}


@st.cache_data(show_spinner=False)
def _schema():
    return list_tables()


def render(df, full):
    ui.page_header("SQL playground",
                   "A live, read-only SQLite warehouse. Write any SELECT query and chart the result.")
    left, right = st.columns([2.2, 1])
    with right:
        st.markdown("**Schema**")
        schema = _schema()
        for _, r in schema.iterrows():
            with st.expander(f'{r["Object"]}  ({r["Type"]}, {r["Rows"]:,} rows)'):
                st.caption(r["Columns"])
        st.info("Tip: `vw_visit` already joins every dimension, so most questions need no JOINs.")
    with left:
        ex = st.selectbox("Start from an example (optional)", ["—"] + list(EXAMPLES))
        default = st.session_state.get("playground_sql", EXAMPLES[list(EXAMPLES)[0]])
        if ex != "—":
            default = EXAMPLES[ex]
        sql = st.text_area("SQL", value=default, height=230, key=f"sql_{abs(hash(default))}",
                           help="Only SELECT / WITH queries. Results are capped at 5,000 rows.")
        run = st.button("Run query", type="primary")

    if run:
        t0 = time.perf_counter()
        try:
            res = run_readonly_query(sql)
        except ValueError as e:                 # blocked by the safety validator
            st.error(f"Blocked: {e}")
            return
        except Exception as e:                  # SQL syntax / runtime error
            st.error(f"SQL error: {e}")
            return
        st.session_state["playground_result"] = res
        st.success(f"{len(res):,} rows in {1000*(time.perf_counter()-t0):.0f} ms")

    res = st.session_state.get("playground_result")
    if res is None or res.empty:
        return
    st.dataframe(res, width="stretch", hide_index=True)
    st.download_button("Download CSV", res.to_csv(index=False), "query_result.csv", "text/csv")

    st.markdown("**Visualise the result**")
    c = st.columns(4)
    kind = c[0].selectbox("Chart", ["bar", "line", "scatter", "pie"])
    x = c[1].selectbox("X / label", res.columns)
    num = res.select_dtypes("number").columns.tolist() or list(res.columns)
    y = c[2].selectbox("Y / value", num, index=min(len(num) - 1, 1 if len(num) > 1 else 0))
    title = c[3].text_input("Title", "")
    fig = charts.auto_chart(res, x=x, y=y, kind=kind, title=title)
    if fig is not None:
        st.plotly_chart(fig, width="stretch")

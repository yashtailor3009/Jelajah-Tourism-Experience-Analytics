"""SQL insights: browse the annotated query library from sql/03_analysis_queries.sql."""
import streamlit as st

import ui
from src import charts
from src.database import run_readonly_query
from src.sql_library import parse_sql_file


@st.cache_data(show_spinner=False)
def _queries():
    return parse_sql_file()


@st.cache_data(show_spinner=False)
def _run(sql: str):
    return run_readonly_query(sql)


def render(df, full):
    ui.page_header("SQL insights",
                   "24 business questions answered in SQL, each with the result, the reason behind it "
                   "and a recommended action")
    qs = _queries()
    sections = list(dict.fromkeys(q.section for q in qs))
    c1, c2 = st.columns([1, 2])
    section = c1.selectbox("Theme", sections)
    in_sec = [q for q in qs if q.section == section]
    # Create the widget ONCE, then look the choice up. (Calling selectbox inside a
    # generator expression creates it once per loop iteration -> DuplicateElementId.)
    chosen = c2.selectbox("Question", [x.title for x in in_sec], key=f"q_{section}")
    q = next(x for x in in_sec if x.title == chosen)

    result = _run(q.sql)
    ui.insight(q.title, q.insight, q.why, q.action)
    left, right = st.columns([1.1, 1])
    with left:
        st.markdown("**Result**")
        st.dataframe(result, width="stretch", hide_index=True, height=360)
        st.download_button("Download result (CSV)", result.to_csv(index=False),
                           f"{q.id}.csv", "text/csv")
    with right:
        fig = charts.auto_chart(result, title=q.title)
        if fig is not None:
            st.plotly_chart(fig, width="stretch")
    with st.expander("Show the SQL", expanded=False):
        st.code(q.sql, language="sql")
    st.caption("Open this query in the SQL playground to modify it.")
    if st.button("Send to playground"):
        st.session_state["playground_sql"] = q.sql
        st.success("Copied. Open 'SQL playground' in the sidebar.")
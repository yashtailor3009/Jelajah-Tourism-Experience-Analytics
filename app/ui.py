"""
ui.py
-----
Reusable visual components for the Streamlit app: global CSS, hero banner,
KPI tiles and the What / Why / Action insight block.

Keeping presentation code here means every page looks the same and the page
modules stay focused on *content*.
"""
from __future__ import annotations

import base64
from functools import lru_cache
from pathlib import Path

import streamlit as st

ASSETS = Path(__file__).resolve().parents[1] / "assets"

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

:root{
  --ink:#13293D; --lagoon:#0B7A75; --terrace:#7BA05B; --marigold:#F2A541;
  --lava:#E4572E; --mist:#EEF4F3; --slate:#5B6B7A; --line:#D8E4E2;
}
html, body, [class*="css"], .stMarkdown, .stText, button, input, textarea, select {
  font-family:'Plus Jakarta Sans', 'Segoe UI', Helvetica, Arial, sans-serif !important;
}
.block-container{padding-top:1.6rem; padding-bottom:3rem; max-width:1320px;}
h1,h2,h3{color:var(--ink); letter-spacing:-.02em;}
h2{font-weight:800;} h3{font-weight:700;}

/* ---------- sidebar: volcanic-stone panel ---------- */
section[data-testid="stSidebar"]{background:var(--ink);}
section[data-testid="stSidebar"] *{color:#E8F1F0 !important;}
section[data-testid="stSidebar"] .stRadio label{padding:.32rem .5rem; border-radius:8px;}
section[data-testid="stSidebar"] .stRadio label:hover{background:rgba(255,255,255,.07);}
section[data-testid="stSidebar"] [data-baseweb="select"] *{color:var(--ink) !important;}
section[data-testid="stSidebar"] [data-baseweb="tag"]{background:var(--lagoon) !important;}
section[data-testid="stSidebar"] [data-baseweb="tag"] *{color:#fff !important;}
section[data-testid="stSidebar"] hr{border-color:rgba(255,255,255,.15);}

/* ---------- hero ---------- */
.hero{display:flex; gap:28px; align-items:center; padding:28px 32px; border-radius:22px;
  background:radial-gradient(120% 140% at 100% 0%, #0E8F88 0%, #0B7A75 35%, #13293D 100%);
  color:#fff; margin-bottom:22px;}
.hero img{width:96px; height:96px; flex:none;}
.hero h1{color:#fff; font-size:2.05rem; font-weight:800; margin:0 0 6px 0; line-height:1.15;}
.hero p{color:#CFE7E4; margin:0; font-size:1.02rem; max-width:760px;}
.hero .num{color:var(--marigold); font-weight:800;}

/* ---------- page header ---------- */
.page-head{margin:4px 0 18px 0;}
.page-head h2{margin:0; font-size:1.7rem;}
.page-head p{color:var(--slate); margin:.25rem 0 0 0; font-size:1rem;}

/* ---------- KPI tiles ---------- */
.kpi{background:#fff; border:1px solid var(--line); border-radius:16px; padding:16px 18px;}
.kpi .label{color:var(--slate); font-size:.84rem; font-weight:600;}
.kpi .value{color:var(--ink); font-size:1.85rem; font-weight:800; line-height:1.2; margin-top:4px;}
.kpi .value.small{font-size:1.05rem; line-height:1.35; padding-top:6px;}
.kpi .note{font-size:.8rem; color:var(--slate); margin-top:2px;}
.kpi .good{color:var(--lagoon); font-weight:700;} .kpi .bad{color:var(--lava); font-weight:700;}

/* ---------- insight block: what / why / action ---------- */
.insight{background:var(--mist); border-radius:16px; padding:18px 20px; margin:6px 0 18px 0;}
.insight h4{margin:0 0 10px 0; color:var(--ink); font-size:1.02rem; font-weight:700;}
.insight .row{display:grid; grid-template-columns:78px 1fr; gap:10px; margin:7px 0; align-items:start;}
.insight .tag{font-size:.74rem; font-weight:700; padding:3px 0; border-radius:20px; text-align:center;}
.tag.what{background:#D4ECE9; color:#085F5B;}
.tag.why{background:#FCE9C9; color:#8A5A0B;}
.tag.act{background:#E2EED7; color:#3F5E26;}
.insight .txt{font-size:.94rem; color:#1F3445; line-height:1.5;}

/* ---------- misc ---------- */
.pill{display:inline-block; background:#fff; border:1px solid var(--line); border-radius:20px;
  padding:3px 11px; margin:0 6px 6px 0; font-size:.82rem; color:var(--ink);}
div[data-testid="stDataFrame"]{border:1px solid var(--line); border-radius:12px;}
.stTabs [data-baseweb="tab-list"]{gap:6px;}
.stTabs [data-baseweb="tab"]{background:var(--mist); border-radius:10px 10px 0 0; padding:8px 16px;}
.stTabs [aria-selected="true"]{background:var(--lagoon) !important; color:#fff !important;}
.footer{color:var(--slate); font-size:.8rem; text-align:center; margin-top:40px;}
</style>
"""


def inject_css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


@lru_cache(maxsize=4)
def img_b64(name: str) -> str:
    return base64.b64encode((ASSETS / name).read_bytes()).decode()


def hero(title_html: str, sub: str) -> None:
    st.markdown(f"""<div class="hero">
        <img src="data:image/png;base64,{img_b64('logo_icon.png')}" alt="Jelajah logo"/>
        <div><h1>{title_html}</h1><p>{sub}</p></div></div>""", unsafe_allow_html=True)


def page_header(title: str, sub: str = "") -> None:
    st.markdown(f'<div class="page-head"><h2>{title}</h2><p>{sub}</p></div>',
                unsafe_allow_html=True)


def kpi(col, label: str, value: str, note: str = "", small: bool = False) -> None:
    col.markdown(f"""<div class="kpi"><div class="label">{label}</div>
        <div class="value{' small' if small else ''}">{value}</div>
        <div class="note">{note}</div></div>""", unsafe_allow_html=True)


def insight(title: str, what: str, why: str, action: str) -> None:
    """Three-line business insight: what happened, why, and what to do."""
    st.markdown(f"""<div class="insight"><h4>{title}</h4>
      <div class="row"><span class="tag what">What</span><span class="txt">{what}</span></div>
      <div class="row"><span class="tag why">Why</span><span class="txt">{why}</span></div>
      <div class="row"><span class="tag act">Action</span><span class="txt">{action}</span></div>
    </div>""", unsafe_allow_html=True)


def footer() -> None:
    st.markdown('<div class="footer">Jelajah Tourism Experience Analytics, built with Python, '
                'SQLite, scikit-learn, Plotly and Streamlit</div>',
                unsafe_allow_html=True)

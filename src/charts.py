"""
charts.py
---------
Plotly figure factory for the Streamlit app.

Principles applied to every chart
* **A title that states the finding**, not just the metric
  ("Ratings dipped when crowds peaked" instead of "Visits by year").
* **Direct labels** on bars and points so readers don't squint at axes.
* **Annotations** for the events that explain the data (eruption, COVID ...).
* **Reference lines** (portfolio average) so every bar has context.
* One consistent, brand-derived palette (see config.PALETTE).
"""
from __future__ import annotations

import math
from typing import Optional

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from .config import BRAND, MODE_COLORS, PALETTE

FONT = "Plus Jakarta Sans, Segoe UI, Helvetica, Arial, sans-serif"


# --------------------------------------------------------------------------- #
# Base theme
# --------------------------------------------------------------------------- #
def style(fig: go.Figure, title: str = "", subtitle: str = "",
          height: int = 420, legend: bool = True) -> go.Figure:
    """Apply the Jelajah look to any Plotly figure."""
    text = f"<b>{title}</b>" + (f"<br><span style='font-size:13px;color:#5B6B7A'>"
                                f"{subtitle}</span>" if subtitle else "")
    fig.update_layout(
        title=dict(text=text, x=0, xanchor="left", font=dict(size=17, color=BRAND["ink"])),
        font=dict(family=FONT, size=13, color=BRAND["ink"]),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        height=height, margin=dict(l=10, r=20, t=80 if subtitle else 56, b=10),
        colorway=PALETTE, showlegend=legend,
        legend=dict(orientation="h", y=-0.15, x=0, title=None),
        hoverlabel=dict(font_family=FONT, bgcolor="white"),
    )
    fig.update_xaxes(showgrid=False, linecolor="#C9D6D5", ticks="")
    fig.update_yaxes(gridcolor="#E3ECEB", zeroline=False)
    return fig


# --------------------------------------------------------------------------- #
# Trend & seasonality
# --------------------------------------------------------------------------- #
EVENTS = {2017: ("Mt Agung eruption, airport closed", -95),
          2018: ("Lombok earthquakes", -60),
          2020: ("COVID-19 border closure", -70)}


def yearly_trend(df: pd.DataFrame) -> go.Figure:
    """Visits (bars) and average rating (line) per year with event annotations."""
    y = df.groupby("VisitYear").agg(Visits=("Rating", "size"),
                                    Rating=("Rating", "mean")).reset_index()
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_bar(x=y["VisitYear"], y=y["Visits"], name="Visits",
                marker_color=BRAND["lagoon"], opacity=0.85,
                text=y["Visits"].map("{:,}".format), textangle=0,
                # big bars: label inside (white); small bars: label above
                textposition=["inside" if v > y["Visits"].max() * 0.15 else "outside"
                              for v in y["Visits"]],
                insidetextanchor="end", textfont=dict(size=11))
    fig.add_scatter(x=y["VisitYear"], y=y["Rating"], name="Avg rating", mode="lines+markers",
                    line=dict(color=BRAND["marigold"], width=3), marker=dict(size=9),
                    secondary_y=True)
    for yr, (label, ay) in EVENTS.items():
        if yr in y["VisitYear"].values:
            v = y.loc[y["VisitYear"] == yr, "Visits"].iloc[0]
            fig.add_annotation(x=yr, y=v, text=label, showarrow=True, arrowhead=2, ay=ay,
                               ax=30, font=dict(size=11, color=BRAND["lava"]),
                               arrowcolor=BRAND["lava"], bgcolor="rgba(255,255,255,.85)")
    small = y[y["Visits"] < 300]
    if not small.empty:                     # warn that tiny samples make ratings jumpy
        r = small.iloc[0]
        fig.add_annotation(x=r["VisitYear"], y=r["Rating"], yref="y2", ay=-30, ax=-40,
                           text="tiny samples (n<300):<br>read with care", showarrow=True,
                           font=dict(size=10, color="#5B6B7A"), arrowcolor="#8AA0A8")
    fig.update_yaxes(title_text="Visits", secondary_y=False,
                     range=[0, y["Visits"].max() * 1.5] if len(y) else None)
    fig.update_yaxes(title_text="Avg rating", secondary_y=True, range=[3.6, 4.8],
                     dtick=0.2, tickformat=".1f", showgrid=False)
    fig.update_xaxes(dtick=1)
    return style(fig, "Ratings dipped when crowds peaked",
                 "Visits per year (bars) vs average rating (line); external shocks explain the falls")


def monthly_pattern(monthly: pd.DataFrame) -> go.Figure:
    """Seasonality chart with dry/wet colouring and best/worst callouts."""
    colors = [BRAND["marigold"] if s == "Dry Season" else "#5FB3A6" for s in monthly["Season"]]
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_bar(x=monthly["Month"], y=monthly["Visits"], marker_color=colors, name="Visits",
                text=monthly["Visits"].map(lambda v: f"{v:,.0f}" if pd.notna(v) else ""),
                textposition="outside")
    fig.add_scatter(x=monthly["Month"], y=monthly["AvgRating"], mode="lines+markers",
                    name="Avg rating", line=dict(color=BRAND["ink"], width=2.5),
                    secondary_y=True)
    valid = monthly.dropna()
    if not valid.empty:
        best = valid.loc[valid["AvgRating"].idxmax()]
        worst = valid.loc[valid["AvgRating"].idxmin()]
        for row, txt, col in [(best, "Best rated", BRAND["lagoon"]),
                              (worst, "Lowest rated", BRAND["lava"])]:
            fig.add_annotation(x=row["Month"], y=row["AvgRating"], yref="y2",
                               text=f"{txt}<br>{row['AvgRating']:.2f}", showarrow=True,
                               ay=-40, font=dict(color=col, size=11), arrowcolor=col)
    fig.update_yaxes(title_text="Visits", secondary_y=False,
                     range=[0, monthly["Visits"].max() * 1.25])
    fig.update_yaxes(title_text="Avg rating", secondary_y=True, showgrid=False,
                     range=[3.8, 4.5])
    return style(fig, "Dry season brings the crowds; September-October brings the best reviews",
                 "Marigold = dry season (Apr-Oct), teal = wet season (Nov-Mar)")


def year_month_heatmap(df: pd.DataFrame) -> go.Figure:
    """Visits heatmap to reveal seasonality *and* trend at the same time."""
    p = df.pivot_table(index="VisitYear", columns="VisitMonth", values="Rating",
                       aggfunc="size", fill_value=0)
    p.columns = [pd.Timestamp(2000, c, 1).strftime("%b") for c in p.columns]
    fig = px.imshow(p, color_continuous_scale=["#F4F9F8", "#5FB3A6", BRAND["lagoon"], BRAND["ink"]],
                    aspect="auto", text_auto=True)
    fig.update_traces(textfont_size=10)
    fig.update_yaxes(dtick=1, title=None)
    fig.update_xaxes(title=None, side="top")
    return style(fig, "Visit calendar", "Darker = more visits. Read across for seasonality, down for trend.",
                 height=430, legend=False)


# --------------------------------------------------------------------------- #
# Attractions
# --------------------------------------------------------------------------- #
def attraction_matrix(summary: pd.DataFrame) -> go.Figure:
    """Volume vs satisfaction quadrant with strategic labels."""
    s = summary.copy()
    avg_r = (s["Avg Rating"] * s["Visits"]).sum() / s["Visits"].sum()
    med_v = s["Visits"].median()
    fig = px.scatter(s, x="Visits", y="Avg Rating", size="Visits", color="AttractionCityName",
                     hover_name="Attraction", log_x=True, size_max=55,
                     color_discrete_sequence=[BRAND["lagoon"], BRAND["marigold"], BRAND["terrace"]],
                     hover_data={"Detractor %": ":.1f", "AttractionType": True,
                                 "AttractionCityName": False})
    fig.add_hline(y=avg_r, line_dash="dot", line_color="#8AA0A8",
                  annotation_text=f"portfolio avg {avg_r:.2f}", annotation_position="bottom right")
    fig.add_vline(x=med_v, line_dash="dot", line_color="#8AA0A8")
    xmin, xmax = s["Visits"].min(), s["Visits"].max()
    quad = [(xmax, 4.92, "STARS: protect & scale", "right", BRAND["lagoon"]),
            (xmin, 4.92, "HIDDEN GEMS: promote", "left", BRAND["terrace"]),
            (xmax, 3.35, "FIX FIRST: high traffic, low joy", "right", BRAND["lava"]),
            (xmin, 3.35, "REVIEW: niche & weak", "left", "#8AA0A8")]
    for x, y, t, anchor, col in quad:
        fig.add_annotation(x=math.log10(x), y=y, text=f"<b>{t}</b>",
                           showarrow=False, xanchor=anchor, font=dict(color=col, size=11))
    for name in ["Kuta Beach - Bali", "Waterbom Bali", "Sacred Monkey Forest Sanctuary",
                 "Mount Semeru Volcano", "Yogyakarta Palace"]:
        r = s[s["Attraction"] == name]
        if not r.empty:
            fig.add_annotation(x=math.log10(r["Visits"].iloc[0]),
                               y=r["Avg Rating"].iloc[0], text=name.replace(" - Bali", ""),
                               showarrow=True, ay=-28, ax=10, font=dict(size=10))
    fig.update_yaxes(range=[3.25, 4.98], title="Average rating")
    fig.update_xaxes(title="Visits (log scale)")
    return style(fig, "Where each attraction stands: volume vs satisfaction",
                 "Bubble size = visits. Dotted lines = portfolio average rating and median volume.",
                 height=560)


def hbar(df: pd.DataFrame, x: str, y: str, title: str, subtitle: str = "",
         fmt: str = "{:.2f}", ref: Optional[float] = None, ref_label: str = "average",
         color_by_ref: bool = True, height: int = 420, xrange=None) -> go.Figure:
    """Horizontal bar with value labels; bars below ``ref`` are coloured as alerts."""
    d = df.sort_values(x)
    if color_by_ref and ref is not None:
        colors = [BRAND["lava"] if v < ref else BRAND["lagoon"] for v in d[x]]
    else:
        colors = BRAND["lagoon"]
    fig = go.Figure(go.Bar(x=d[x], y=d[y], orientation="h", marker_color=colors,
                           text=d[x].map(fmt.format), textposition="outside", cliponaxis=False))
    if ref is not None:
        fig.add_vline(x=ref, line_dash="dot", line_color=BRAND["marigold"], line_width=2,
                      annotation_text=f"{ref_label} {fmt.format(ref)}",
                      annotation_font_color="#9A6A16")
    if xrange:
        fig.update_xaxes(range=xrange)
    fig.update_yaxes(title=None, gridcolor="rgba(0,0,0,0)")
    fig.update_xaxes(title=None, showticklabels=False)
    return style(fig, title, subtitle, height=height, legend=False)


def rating_distribution(df: pd.DataFrame) -> go.Figure:
    """Rating histogram coloured as detractor / neutral / promoter."""
    c = df["Rating"].value_counts().reindex([1, 2, 3, 4, 5], fill_value=0)
    pct = 100 * c / max(c.sum(), 1)
    colors = [BRAND["lava"], BRAND["lava"], "#B8C4C2", BRAND["terrace"], BRAND["lagoon"]]
    fig = go.Figure(go.Bar(x=[f"{i}★" for i in c.index], y=pct, marker_color=colors,
                           text=[f"{p:.1f}%" for p in pct], textposition="outside"))
    fig.update_yaxes(title="% of visits", range=[0, max(pct.max() * 1.25, 1)])
    return style(fig, "Almost 4 in 5 visits are rated 4 or 5 stars",
                 "Red = 1-2★ (detractor), grey = 3★, green = 4-5★ (promoter)",
                 height=380, legend=False)


# --------------------------------------------------------------------------- #
# Travellers
# --------------------------------------------------------------------------- #
def mode_donut(df: pd.DataFrame) -> go.Figure:
    c = df["VisitModeName"].value_counts()
    fig = go.Figure(go.Pie(labels=c.index, values=c.values, hole=0.6, sort=False,
                           marker=dict(colors=[MODE_COLORS.get(i, "#999") for i in c.index]),
                           textinfo="label+percent", textposition="outside"))
    top = c.idxmax() if len(c) else "-"
    fig.add_annotation(text=f"<b>{top}</b><br>largest party", showarrow=False,
                       font=dict(size=14))
    return style(fig, "Bali is a couples' destination", "Share of visits by travel party",
                 height=400, legend=False)


def stacked_share(ct: pd.DataFrame, title: str, subtitle: str = "") -> go.Figure:
    """100% stacked horizontal bars (e.g. visit-mode mix by continent)."""
    fig = go.Figure()
    for mode in [m for m in ["Couples", "Family", "Friends", "Solo", "Business"] if m in ct]:
        fig.add_bar(y=ct.index, x=ct[mode], name=mode, orientation="h",
                    marker_color=MODE_COLORS[mode],
                    text=ct[mode].map(lambda v: f"{v:.0f}%" if v >= 6 else ""),
                    textposition="inside", insidetextanchor="middle")
    fig.update_layout(barmode="stack")
    fig.update_xaxes(range=[0, 100], title="% of visits", ticksuffix="%")
    fig.update_yaxes(title=None)
    return style(fig, title, subtitle, height=380)


def covisit_heatmap(m: pd.DataFrame) -> go.Figure:
    short = [s.replace(" Sanctuary", "").replace(" - Bali", "") for s in m.index]
    fig = px.imshow(m.values, x=short, y=short, text_auto=True,
                    color_continuous_scale=["#FFFFFF", "#9FD3CC", BRAND["lagoon"], BRAND["ink"]])
    fig.update_xaxes(tickangle=-40)
    return style(fig, "Attractions visited by the same traveller",
                 "Cell = travellers who reviewed both. The Ubud cluster stands out.",
                 height=560, legend=False)


def world_map(country_summary: pd.DataFrame, metric: str = "Visits") -> go.Figure:
    scale = ([[0, "#E6F2F1"], [0.3, "#5FB3A6"], [1, BRAND["ink"]]] if metric == "Visits"
             else [[0, BRAND["lava"]], [0.5, "#F6E7C8"], [1, BRAND["lagoon"]]])
    fig = px.choropleth(country_summary, locations="Country", locationmode="country names",
                        color=metric, hover_name="Country", color_continuous_scale=scale,
                        hover_data={"Visits": ":,", "Avg Rating": ":.2f", "Country": False})
    fig.update_geos(showframe=False, showcoastlines=False, projection_type="natural earth",
                    bgcolor="rgba(0,0,0,0)", showland=True, landcolor="#F1F5F4")
    title = ("Where travellers come from" if metric == "Visits"
             else "How satisfied each source market is")
    return style(fig, title, "Hover for details", height=480, legend=False)


# --------------------------------------------------------------------------- #
# Generic helper for SQL result sets
# --------------------------------------------------------------------------- #
def auto_chart(df: pd.DataFrame, x: Optional[str] = None, y: Optional[str] = None,
               kind: str = "bar", title: str = "") -> Optional[go.Figure]:
    """Best-effort chart for an arbitrary query result."""
    if df.empty or df.shape[1] < 2:
        return None
    num = df.select_dtypes("number").columns.tolist()
    cat = [c for c in df.columns if c not in num]
    x = x or (cat[0] if cat else df.columns[0])
    y = y or next((c for c in num if c != x), None)
    if y is None:
        return None
    d = df.head(40)
    if kind == "line":
        fig = px.line(d, x=x, y=y, markers=True)
        fig.update_traces(line_color=BRAND["lagoon"], line_width=3)
    elif kind == "scatter":
        fig = px.scatter(d, x=x, y=y, color_discrete_sequence=[BRAND["lagoon"]])
    elif kind == "pie":
        fig = px.pie(d, names=x, values=y, hole=0.5, color_discrete_sequence=PALETTE)
    else:
        fig = px.bar(d, x=x, y=y, text_auto=".3~s", color_discrete_sequence=[BRAND["lagoon"]])
        fig.update_traces(textposition="outside", cliponaxis=False)
    return style(fig, title or f"{y} by {x}", height=420, legend=kind == "pie")

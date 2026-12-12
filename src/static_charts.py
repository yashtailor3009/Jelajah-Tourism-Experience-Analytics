"""
static_charts.py
----------------
Matplotlib versions of the key charts, styled to the Jelajah brand, for the
PDF report (Plotly is interactive-only; print needs static, high-DPI images).

Each function takes the result of a query from the SQL library (so the report
is driven by exactly the same SQL as the app) and returns a saved PNG path.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt                     # noqa: E402
import numpy as np                                  # noqa: E402
import pandas as pd                                 # noqa: E402
from matplotlib import font_manager                 # noqa: E402

from .config import ASSETS_DIR, BRAND, MODE_COLORS  # noqa: E402

# Register the brand font if present (falls back to DejaVu Sans otherwise)
for f in (ASSETS_DIR / "fonts").glob("*.ttf"):
    font_manager.fontManager.addfont(str(f))
plt.rcParams.update({
    "font.family": ["Plus Jakarta Sans", "DejaVu Sans"],
    "font.size": 10, "axes.edgecolor": "#C9D6D5", "axes.labelcolor": BRAND["ink"],
    "xtick.color": "#4A5B6A", "ytick.color": "#4A5B6A", "axes.spines.top": False,
    "axes.spines.right": False, "axes.titleweight": "bold", "axes.titlesize": 12,
    "axes.titlecolor": BRAND["ink"], "axes.titlelocation": "left", "figure.dpi": 100,
})
INK, LAGOON, MARIGOLD, LAVA, TERRACE = (BRAND[k] for k in
                                        ("ink", "lagoon", "marigold", "lava", "terrace"))


def _save(fig, out: Path) -> Path:
    fig.tight_layout()
    fig.savefig(out, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return out


def _subtitle(ax, text: str) -> None:
    ax.text(0, 1.02, text, transform=ax.transAxes, fontsize=8.5, color="#5B6B7A", va="bottom")


# --------------------------------------------------------------------------- #
def yearly_trend(d: pd.DataFrame, out: Path) -> Path:
    fig, ax = plt.subplots(figsize=(8.2, 3.6))
    bars = ax.bar(d["VisitYear"], d["visits"], color=LAGOON, alpha=.88, width=.7)
    for b, v in zip(bars, d["visits"]):
        ax.text(b.get_x() + b.get_width() / 2, v + 250, f"{v:,}", ha="center", fontsize=7.5,
                color=INK)
    ax.set_ylim(0, d["visits"].max() * 1.5)
    ax.set_ylabel("Visits")
    ax2 = ax.twinx()
    ax2.plot(d["VisitYear"], d["avg_rating"], color=MARIGOLD, lw=2.5, marker="o")
    ax2.set_ylim(3.6, 4.8)
    ax2.set_ylabel("Average rating")
    ax2.spines["right"].set_visible(True)
    for yr, txt, dy in [(2017, "Mt Agung eruption", 4600), (2018, "Lombok quakes", 3400),
                        (2020, "COVID-19", 3000)]:
        v = int(d.loc[d["VisitYear"] == yr, "visits"].iloc[0])
        ax.annotate(txt, (yr, v + 700), (yr + .25, v + dy), fontsize=8, color=LAVA,
                    arrowprops=dict(arrowstyle="->", color=LAVA))
    ax.set_xticks(d["VisitYear"])
    ax.set_title("Ratings dipped when crowds peaked", pad=16)
    _subtitle(ax, "Visits per year (bars) and average rating (line). 2020-22 ratings rest on small samples.")
    return _save(fig, out)


def monthly(d: pd.DataFrame, out: Path) -> Path:
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    fig, ax = plt.subplots(figsize=(8.2, 3.4))
    cols = [MARIGOLD if s == "Dry Season" else "#5FB3A6" for s in d["season"]]
    ax.bar(months, d["visits"], color=cols)
    ax.set_ylim(0, d["visits"].max() * 1.3)
    ax.set_ylabel("Visits")
    ax2 = ax.twinx()
    ax2.plot(months, d["avg_rating"], color=INK, lw=2, marker="o")
    ax2.set_ylim(3.9, 4.35)
    ax2.spines["right"].set_visible(True)
    best, worst = d["avg_rating"].idxmax(), d["avg_rating"].idxmin()
    for i, label, c in [(best, "best", LAGOON), (worst, "lowest", LAVA)]:
        ax2.annotate(f"{label} {d['avg_rating'][i]:.2f}", (i, d["avg_rating"][i]),
                     (i - 1.2, d["avg_rating"][i] + .06), color=c, fontsize=8,
                     arrowprops=dict(arrowstyle="->", color=c))
    ax.set_title("Dry-season crowds; September-October has the happiest visitors", pad=16)
    _subtitle(ax, "Marigold = dry season (Apr-Oct), teal = wet season (Nov-Mar). Line = average rating.")
    return _save(fig, out)


def hbar(d: pd.DataFrame, label: str, value: str, out: Path, title: str, subtitle: str,
         ref: float | None = None, fmt: str = "{:.2f}", xlim=None, h: float = 3.6) -> Path:
    d = d.sort_values(value)
    fig, ax = plt.subplots(figsize=(8.2, h))
    cols = [LAVA if (ref is not None and v < ref) else LAGOON for v in d[value]]
    ax.barh(d[label], d[value], color=cols, height=.65)
    for y, v in enumerate(d[value]):
        ax.text(v, y, " " + fmt.format(v), va="center", fontsize=8, color=INK)
    if ref is not None:
        ax.axvline(ref, color=MARIGOLD, ls=":", lw=2)
        ax.text(ref, len(d) - .3, f" average {fmt.format(ref)}", color="#9A6A16", fontsize=8)
    if xlim:
        ax.set_xlim(*xlim)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.set_title(title, pad=16)
    _subtitle(ax, subtitle)
    return _save(fig, out)


def quadrant(d: pd.DataFrame, out: Path) -> Path:
    fig, ax = plt.subplots(figsize=(8.2, 4.6))
    city_col = {"Bali": LAGOON, "Yogyakarta": MARIGOLD, "Malang": TERRACE}
    ax.scatter(d["visits"], d["avg_rating"], s=np.sqrt(d["visits"]) * 6,
               c=[city_col[c] for c in d["city"]], alpha=.8, edgecolor="white")
    avg = (d["visits"] * d["avg_rating"]).sum() / d["visits"].sum()
    ax.axhline(avg, ls=":", color="#8AA0A8")
    ax.axvline(d["visits"].median(), ls=":", color="#8AA0A8")
    ax.set_xscale("log")
    ax.set_ylim(3.3, 4.95)
    for name in ["Kuta Beach - Bali", "Waterbom Bali", "Sacred Monkey Forest Sanctuary",
                 "Mount Semeru Volcano", "Yogyakarta Palace", "Bromo Tengger Semeru National Park"]:
        r = d[d["Attraction"] == name].iloc[0]
        right_side = r["visits"] > 5000             # big bubbles: label to the left
        ax.annotate(name.replace(" - Bali", "").replace(" Sanctuary", ""),
                    (r["visits"], r["avg_rating"]), (-8 if right_side else 6, 10),
                    textcoords="offset points", fontsize=7.5, ha="right" if right_side else "left")
    for x, y, t, c, ha in [(.99, .97, "STARS", LAGOON, "right"), (.01, .97, "HIDDEN GEMS", TERRACE, "left"),
                           (.99, .03, "FIX FIRST", LAVA, "right"), (.01, .03, "REVIEW", "#8AA0A8", "left")]:
        ax.text(x, y, t, transform=ax.transAxes, color=c, fontweight="bold", ha=ha,
                va="top" if y > .5 else "bottom", fontsize=9)
    for city, c in city_col.items():
        ax.scatter([], [], c=c, label=city, s=40)
    ax.legend(frameon=False, loc="lower center", ncol=3, bbox_to_anchor=(.5, -.28))
    ax.set_xlabel("Visits (log scale)")
    ax.set_ylabel("Average rating")
    ax.set_title("Attraction portfolio: volume vs satisfaction", pad=16)
    _subtitle(ax, f"Bubble size = visits. Dotted lines = portfolio average ({avg:.2f}) and median volume.")
    return _save(fig, out)


def mode_by_continent(d: pd.DataFrame, out: Path) -> Path:
    fig, ax = plt.subplots(figsize=(8.2, 3.2))
    left = np.zeros(len(d))
    for mode in ["Couples", "Family", "Friends", "Solo", "Business"]:
        v = d[f"{mode.lower()}_pct"].values
        ax.barh(d["Continent"], v, left=left, color=MODE_COLORS[mode], label=mode, height=.6)
        for i, (l, x) in enumerate(zip(left, v)):
            if x >= 7:
                ax.text(l + x / 2, i, f"{x:.0f}%", ha="center", va="center", color="white", fontsize=8)
        left += v
    ax.set_xlim(0, 100)
    ax.invert_yaxis()
    ax.legend(ncol=5, frameon=False, loc="lower center", bbox_to_anchor=(.5, -.32), fontsize=8)
    ax.tick_params(axis="y", length=0)
    ax.set_title("Every continent travels differently", pad=16)
    _subtitle(ax, "Share of each continent's visits by travel party")
    return _save(fig, out)


def segments(d: pd.DataFrame, out: Path) -> Path:
    fig, ax = plt.subplots(figsize=(8.2, 3.0))
    x = np.arange(len(d))
    ax.bar(x - .2, d["pct_travellers"], .4, color="#9FD3CC", label="% of travellers")
    ax.bar(x + .2, d["pct_visits"], .4, color=LAGOON, label="% of visits")
    for i, (a, b) in enumerate(zip(d["pct_travellers"], d["pct_visits"])):
        ax.text(i - .2, a + 1.5, f"{a:.1f}%", ha="center", fontsize=8)
        ax.text(i + .2, b + 1.5, f"{b:.1f}%", ha="center", fontsize=8)
    ax.set_xticks(x, [s.split(". ")[1] for s in d["segment"]])
    ax.set_ylim(0, 85)
    ax.legend(frameon=False)
    ax.set_title("A small loyal core punches above its weight", pad=16)
    _subtitle(ax, "Loyal travellers are 5.6% of people but generate 19.5% of visits")
    return _save(fig, out)


def kuta_vs_waterbom(d: pd.DataFrame, out: Path) -> Path:
    fig, ax = plt.subplots(figsize=(8.2, 3.0))
    for name, c in [("Waterbom Bali", LAGOON), ("Kuta Beach - Bali", LAVA)]:
        s = d[(d["Attraction"] == name) & (d["VisitYear"] >= 2015)]
        ax.plot(s["VisitYear"], s["avg_rating"], marker="o", lw=2.5, color=c, label=name)
        last = s.iloc[-1]
        ax.text(last["VisitYear"] + .1, last["avg_rating"], f"{last['avg_rating']:.2f}",
                va="center", color=c, fontsize=8)
    ax.set_ylim(3, 5)
    ax.legend(frameon=False, loc="center left")
    ax.set_title("Managed beats unmanaged, every single year", pad=16)
    _subtitle(ax, "Average rating 2015-2019 (years with 100+ visits for Kuta)")
    return _save(fig, out)


def model_vs_baseline(metrics: dict, out: Path) -> Path:
    r, c, rec = metrics["regression"], metrics["classification"], metrics["recommender"]
    groups = [("Rating MAE\n(lower = better)", r["Baseline_MAE"], r["MAE"]),
              ("Travel-party\nmacro-F1", c["Baseline_Macro_F1"], c["Macro_F1"]),
              ("Recommender\nHitRate@3", rec["Popularity_HitRate@3"], rec["HitRate@3"])]
    fig, ax = plt.subplots(figsize=(8.2, 2.9))
    x = np.arange(len(groups))
    ax.bar(x - .18, [g[1] for g in groups], .36, color="#C9D6D5", label="Naive baseline")
    ax.bar(x + .18, [g[2] for g in groups], .36, color=LAGOON, label="Our model")
    for i, g in enumerate(groups):
        ax.text(i - .18, g[1] + .015, f"{g[1]:.3f}", ha="center", fontsize=8)
        ax.text(i + .18, g[2] + .015, f"{g[2]:.3f}", ha="center", fontsize=8, fontweight="bold")
    ax.set_xticks(x, [g[0] for g in groups])
    ax.set_ylim(0, 1)
    ax.legend(frameon=False, ncol=2)
    ax.set_title("Every model beats its naive baseline", pad=16)
    _subtitle(ax, "Baselines: predict the average rating / always 'Couples' / recommend the most popular")
    return _save(fig, out)

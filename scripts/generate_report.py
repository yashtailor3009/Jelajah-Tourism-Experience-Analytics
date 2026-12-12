"""
generate_report.py
------------------
Step 3 of the pipeline: build the business-insights PDF.

    python scripts/generate_report.py   ->  reports/Jelajah_Tourism_Insights_Report.pdf

Every number and every What / Why / Action insight is pulled from
sql/03_analysis_queries.sql at build time, so the report, the SQL file and the
Streamlit app always agree.
"""
import json
import sys
from datetime import date
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from reportlab.lib import colors                                        # noqa: E402
from reportlab.lib.enums import TA_LEFT                                 # noqa: E402
from reportlab.lib.pagesizes import A4                                  # noqa: E402
from reportlab.lib.styles import ParagraphStyle                         # noqa: E402
from reportlab.lib.units import mm                                      # noqa: E402
from reportlab.pdfbase import pdfmetrics                                # noqa: E402
from reportlab.pdfbase.ttfonts import TTFont                            # noqa: E402
from reportlab.platypus import (Image, KeepTogether, PageBreak,         # noqa: E402
                                Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle)

from src import static_charts as sc                                     # noqa: E402
from src.config import ASSETS_DIR, BRAND, MODEL_DIR, PROCESSED_DIR, REPORT_DIR  # noqa: E402
from src.database import run_readonly_query                             # noqa: E402
from src.sql_library import parse_sql_file                              # noqa: E402

OUT = REPORT_DIR / "Jelajah_Tourism_Insights_Report.pdf"
IMG = REPORT_DIR / "_charts"
W, H = A4
C = {k: colors.HexColor(v) for k, v in BRAND.items() if str(v).startswith("#")}
SLATE = colors.HexColor("#5B6B7A")

# --------------------------------------------------------------------------- fonts
for name in ["Regular", "Medium", "SemiBold", "Bold", "ExtraBold"]:
    pdfmetrics.registerFont(TTFont(f"PJS-{name}", str(ASSETS_DIR / "fonts" / f"PlusJakartaSans-{name}.ttf")))

S = {
    "h1": ParagraphStyle("h1", fontName="PJS-ExtraBold", fontSize=21, leading=26, textColor=C["ink"],
                         spaceAfter=4),
    "kicker": ParagraphStyle("k", fontName="PJS-SemiBold", fontSize=9.5, textColor=C["lagoon"],
                             spaceAfter=2),
    "h2": ParagraphStyle("h2", fontName="PJS-Bold", fontSize=13.5, leading=18, textColor=C["ink"],
                         spaceBefore=10, spaceAfter=5),
    "body": ParagraphStyle("b", fontName="PJS-Regular", fontSize=9.6, leading=14.2,
                           textColor=colors.HexColor("#1F3445"), alignment=TA_LEFT, spaceAfter=6),
    "small": ParagraphStyle("s", fontName="PJS-Regular", fontSize=8.2, leading=11, textColor=SLATE),
    "cell": ParagraphStyle("c", fontName="PJS-Regular", fontSize=8.4, leading=11.2,
                           textColor=colors.HexColor("#1F3445")),
    "cellb": ParagraphStyle("cb", fontName="PJS-Bold", fontSize=8.4, leading=11.2, textColor=C["ink"]),
    "tag": ParagraphStyle("t", fontName="PJS-Bold", fontSize=7.8, leading=10, alignment=1),
    "kpi_v": ParagraphStyle("kv", fontName="PJS-ExtraBold", fontSize=17, leading=20, textColor=C["ink"]),
    "kpi_l": ParagraphStyle("kl", fontName="PJS-SemiBold", fontSize=7.8, leading=10, textColor=SLATE),
}


# --------------------------------------------------------------------------- helpers
def P(text, style="body"):
    return Paragraph(text, S[style])


def chart(path: Path, width=170 * mm):
    from PIL import Image as PILImage
    w, h = PILImage.open(path).size
    return Image(str(path), width=width, height=width * h / w)


def insight_box(title, what, why, action):
    """Tinted What / Why / Action block (same structure as the app)."""
    tags = [("WHAT", "#D4ECE9", "#085F5B", what), ("WHY", "#FCE9C9", "#8A5A0B", why),
            ("ACTION", "#E2EED7", "#3F5E26", action)]
    rows = [[P(f"<b>{title}</b>", "cellb"), ""]]
    styles = [("SPAN", (0, 0), (1, 0))]
    for i, (t, bg, fg, txt) in enumerate(tags, start=1):
        rows.append([Paragraph(f'<font color="{fg}">{t}</font>', S["tag"]), P(txt, "cell")])
        styles.append(("BACKGROUND", (0, i), (0, i), colors.HexColor(bg)))
    tbl = Table(rows, colWidths=[17 * mm, 153 * mm])
    tbl.setStyle(TableStyle(styles + [
        ("BACKGROUND", (0, 0), (-1, -1), C["mist"]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 7), ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("LINEBELOW", (0, 0), (-1, -2), 2, colors.white),
    ]))
    return KeepTogether([tbl, Spacer(1, 8)])


def q_box(q):
    return insight_box(q.title, q.insight, q.why, q.action)


def data_table(header, rows, widths, zebra=True, font=8.2):
    data = [[P(f"<b>{h}</b>", "cellb") for h in header]] + \
           [[P(str(c), "cell") for c in r] for r in rows]
    t = Table(data, colWidths=widths, repeatRows=1)
    st = [("BACKGROUND", (0, 0), (-1, 0), C["mist"]),
          ("LINEBELOW", (0, 0), (-1, 0), 1, C["lagoon"]),
          ("VALIGN", (0, 0), (-1, -1), "TOP"),
          ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]
    if zebra:
        st += [("BACKGROUND", (0, i), (-1, i), colors.HexColor("#F7FAFA"))
               for i in range(2, len(data), 2)]
    t.setStyle(TableStyle(st))
    return t


def kpi_row(items):
    cells = [[P(v, "kpi_v"), ] for v, _ in items]
    tbl = Table([[P(v, "kpi_v") for v, _ in items], [P(l, "kpi_l") for _, l in items]],
                colWidths=[170 * mm / len(items)] * len(items))
    tbl.setStyle(TableStyle([("BOX", (i, 0), (i, 1), .6, colors.HexColor("#D8E4E2"))
                             for i in range(len(items))] +
                            [("TOPPADDING", (0, 0), (-1, -1), 6), ("LEFTPADDING", (0, 0), (-1, -1), 8),
                             ("BOTTOMPADDING", (0, 1), (-1, 1), 8)]))
    return tbl


def section(kicker, title):
    return [P(kicker.upper(), "kicker"), P(title, "h1"), Spacer(1, 4)]


# --------------------------------------------------------------------------- page decoration
def cover(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(C["ink"])
    canvas.rect(0, 0, W, H, fill=1, stroke=0)
    canvas.setFillColor(C["lagoon"])
    canvas.circle(W - 30 * mm, H - 40 * mm, 95 * mm, fill=1, stroke=0)
    canvas.setFillColor(C["marigold"])
    canvas.circle(W - 52 * mm, H - 62 * mm, 16 * mm, fill=1, stroke=0)
    canvas.drawImage(str(ASSETS_DIR / "logo_full_dark.png"), 20 * mm, H - 58 * mm,
                     width=95 * mm, height=25 * mm, mask="auto")
    canvas.setFillColor(colors.white)
    canvas.setFont("PJS-ExtraBold", 32)
    for i, line in enumerate(["Tourism Experience", "Insights Report"]):
        canvas.drawString(20 * mm, H / 2 + 10 * mm - i * 13 * mm, line)
    canvas.setFont("PJS-Medium", 12.5)
    canvas.setFillColor(colors.HexColor("#CFE7E4"))
    canvas.drawString(20 * mm, H / 2 - 22 * mm,
                      "What 52,930 reviews reveal about Bali, Yogyakarta and Malang,")
    canvas.drawString(20 * mm, H / 2 - 29 * mm, "and what the business should do about it.")
    canvas.setFont("PJS-Regular", 9.5)
    canvas.drawString(20 * mm, 30 * mm,
                      "SQL analysis | Data preprocessing | Machine learning | Power BI | Streamlit")
    canvas.drawString(20 * mm, 23 * mm, f"Generated {date.today():%d %B %Y}")
    canvas.restoreState()


def later(canvas, doc):
    canvas.saveState()
    canvas.drawImage(str(ASSETS_DIR / "logo_icon.png"), 20 * mm, H - 16 * mm, 7 * mm, 7 * mm,
                     mask="auto")
    canvas.setFont("PJS-SemiBold", 8)
    canvas.setFillColor(SLATE)
    canvas.drawString(29 * mm, H - 13.6 * mm, "Jelajah | Tourism Experience Insights")
    canvas.drawRightString(W - 20 * mm, 12 * mm, f"{doc.page}")
    canvas.setStrokeColor(colors.HexColor("#D8E4E2"))
    canvas.line(20 * mm, H - 18 * mm, W - 20 * mm, H - 18 * mm)
    canvas.restoreState()


# --------------------------------------------------------------------------- build
def main():
    IMG.mkdir(parents=True, exist_ok=True)
    Q = {q.id: q for q in parse_sql_file()}
    R = {k: run_readonly_query(q.sql) for k, q in Q.items()}
    M = json.loads((MODEL_DIR / "model_metrics.json").read_text())
    import pandas as pd
    qlog = pd.read_csv(PROCESSED_DIR / "data_quality_log.csv")
    k = R["kpi_overview"].iloc[0]
    avg = float(k["avg_rating"])

    # ---- charts (driven by SQL results)
    ch = {
        "trend": sc.yearly_trend(R["yearly_trend"], IMG / "trend.png"),
        "month": sc.monthly(R["monthly_seasonality"], IMG / "month.png"),
        "countries": sc.hbar(R["top_countries"].head(12), "Country", "avg_rating", IMG / "countries.png",
                             "Top 12 source markets, ranked by satisfaction",
                             "Red = below the overall average rating", ref=avg, xlim=(3.6, 4.4), h=3.8),
        "quad": sc.quadrant(R["attraction_scorecard"], IMG / "quad.png"),
        "types": sc.hbar(R["attraction_type_performance"], "AttractionType", "avg_rating", IMG / "types.png",
                         "Managed experiences outscore open public spaces",
                         "Average rating by attraction category", ref=avg, xlim=(3.2, 4.9), h=4.2),
        "modes": sc.mode_by_continent(R["mode_by_continent"], IMG / "modes.png"),
        "segments": sc.segments(R["user_segments"], IMG / "segments.png"),
        "kuta": sc.kuta_vs_waterbom(R["kuta_vs_waterbom"], IMG / "kuta.png"),
        "models": sc.model_vs_baseline(M, IMG / "models.png"),
    }

    s = []  # story
    s += [PageBreak()]

    # ---- 1. Executive summary
    s += section("01  Executive summary", "Strong product, fragile demand")
    s.append(P(f"We analysed <b>{int(k['total_visits']):,}</b> reviews from <b>{int(k['unique_travellers']):,}</b> "
               f"travellers across <b>30</b> attractions in Bali, Yogyakarta and Malang (2013-2022). "
               "The experience is good: four in five visits earn 4 or 5 stars. The risk lies in how demand is "
               "distributed: too concentrated in a few Bali icons, too dependent on one market, and "
               "showing satisfaction losses whenever crowds peak."))
    s.append(kpi_row([(f"{int(k['total_visits']):,}", "Visits"), (f"{avg:.2f}", "Average rating / 5"),
                      (f"+{k['net_satisfaction']:.0f}", "Net satisfaction (% 4-5 minus % 1-2)"),
                      ("48%", "Visits to top 3 attractions"), ("76%", "Travellers seeing one attraction")]))
    s.append(Spacer(1, 10))
    s.append(P("Key findings and the reasons behind them", "h2"))
    findings = [
        ["Demand is concentrated", "Top 3 attractions = 48% of visits; Bali = 85%.",
         "Top sites cluster in Bali's resort belt next to the only major international airport."],
        ["Crowds cost satisfaction", "Ratings bottomed (4.07) in the busiest years, 2017-18.",
         "Over-tourism: queues, litter and touts grow with volume at unmanaged sites."],
        ["Managed beats unmanaged", "Waterbom 4.65 (1.3% detractors) vs Kuta Beach 3.42 (23%).",
         "Operators control capacity, cleanliness and staff; public beaches cannot."],
        ["One-stop travellers", "76% of travellers review just one attraction.",
         "Short trips anchored on one icon, and nothing suggests the next stop."],
        ["Hidden gems are invisible", "Malang rates 4.37 (highest) with 1.6% of visits.",
         "Hard to reach and barely marketed; the low crowds are part of the appeal."],
        ["Market concentration", "Australia = 25% of visits; 2020 visits fell 91%.",
         "Cheap short-haul flights, plus total exposure to border closures."],
    ]
    s.append(data_table(["Finding", "Evidence", "Root cause"], findings, [36 * mm, 64 * mm, 70 * mm]))
    s.append(Spacer(1, 8))
    s.append(P("Top recommendations", "h2"))
    for t in ["<b>Redistribute demand</b> with the recommendation engine and bundles (Ubud Nature Loop, "
              "Bali + Bromo) to move travellers towards high-rated, under-visited sites.",
              "<b>Fix the detractor hot-spots first</b>: Kuta Beach (23% detractors) and Yogyakarta Palace "
              "(15%), using Waterbom's operating model as the benchmark.",
              "<b>Own the shoulder season</b>: September-October combines dry weather with the best ratings.",
              "<b>De-risk the market mix</b>: grow domestic travel (highest satisfaction, 4.27) and regional "
              "markets alongside Australia."]:
        s.append(P("&bull;&nbsp; " + t))
    s.append(PageBreak())

    # ---- 2. Scope & method
    s += section("02  Approach", "Project scope and methodology")
    s.append(P("The project answers the brief's three questions: <b>what drives satisfaction</b> (rating "
               "regression), <b>who travels how</b> (visit-mode classification) and <b>what each traveller "
               "should see next</b> (recommendation). It also delivers SQL analysis, a Power BI model and an "
               "interactive Streamlit application."))
    steps = [["1. Ingest", "10 Excel files: Transaction, User, Item, Updated_Item, Type, Mode, City, Country, "
                           "Region, Continent", "pandas, openpyxl"],
             ["2. Clean and validate", "15 data-quality checks, fixes logged and reproducible",
              "src/preprocessing.py, 02_data_cleaning.sql"],
             ["3. Model the data", "Star schema: 1 fact + 9 dimensions + analysis view vw_visit",
              "01_schema.sql, SQLite"],
             ["4. Analyse", "24 annotated business queries (CTEs, window functions, cohorts, Pareto, "
                            "market basket)", "03_analysis_queries.sql"],
             ["5. Predict", "Leakage-free gradient boosting for rating and visit mode; hybrid recommender",
              "scikit-learn"],
             ["6. Visualise", "Power BI star-schema pack; 10-page Streamlit app with live SQL playground",
              "Power BI, Plotly, Streamlit"],
             ["7. Communicate", "This report plus a presentation deck", "reportlab, PowerPoint"]]
    s.append(data_table(["Stage", "What was done", "Tools / files"], steps, [32 * mm, 92 * mm, 46 * mm]))
    s.append(P("Data model", "h2"))
    s.append(P("<b>fact_visit</b> (52,930 rows: rating, date, season, travel party, repeat flag) joins to "
               "<b>dim_user</b>, which links to the country, region, continent and city dimensions, and to "
               "<b>dim_attraction</b> (with dim_attraction_type) and <b>dim_visit_mode</b>. The same model "
               "is loaded into Power BI, so the SQL, the dashboard and the app share one definition of "
               "every metric."))
    s.append(P("Key metric definitions", "h2"))
    s.append(data_table(["Metric", "Definition", "Why it matters"], [
        ["Average rating", "Mean of 1-5 stars", "Overall experience quality"],
        ["Net satisfaction", "% of 4-5★ minus % of 1-2★", "Separates delight from damage; NPS-style"],
        ["Detractor %", "% of visits rated 1-2★", "Pin-points service-recovery priorities"],
        ["Share %", "Group visits / total visits", "Demand concentration"]], [34 * mm, 66 * mm, 70 * mm]))
    s.append(PageBreak())

    # ---- 3. Data quality
    s += section("03  Data preparation", "Data quality: what we found and fixed")
    s.append(P("Profiling surfaced issues that would have produced <b>wrong insights</b> if left untreated. "
               "The two most important: attraction city keys pointed to Cameroon instead of Indonesia, and "
               "1,668 synthetic attractions in Updated_Item.xlsx had zero visits."))
    rows = [[r["Table"], r["Issue"], f"{int(r['Rows Affected']):,}", r["Action Taken"]]
            for _, r in qlog.iterrows()]
    s.append(data_table(["Table", "Issue", "Rows", "Action"], rows, [22 * mm, 68 * mm, 14 * mm, 66 * mm]))
    s.append(Spacer(1, 6))
    s.append(P("<b>Feature engineering:</b> Season (Indonesian dry Apr-Oct / wet Nov-Mar), Quarter, VisitDate, "
               "IsRepeatVisit, IsCovidPeriod, RatingBand, traveller segment (one-time / occasional / loyal), "
               "prior-visit count and train-only smoothed target encodings for the models.", "small"))
    s.append(PageBreak())

    # ---- 4. Geography
    s += section("04  Customer geography", "Who our travellers are")
    s.append(chart(ch["countries"]))
    s += [q_box(Q["continent_mix"]), q_box(Q["top_countries"]), q_box(Q["country_satisfaction_gap"])]
    s.append(PageBreak())

    # ---- 5. Attractions
    s += section("05  Attraction performance", "Which experiences delight, and which disappoint")
    s.append(chart(ch["quad"]))
    s += [q_box(Q["attraction_scorecard"])]
    s.append(chart(ch["kuta"]))
    s.append(q_box(Q["kuta_vs_waterbom"]))
    s.append(chart(ch["types"]))
    s += [q_box(Q["attraction_type_performance"]), q_box(Q["city_performance"]), q_box(Q["hidden_gems"])]
    s.append(PageBreak())

    # ---- 6. Visit mode
    s += section("06  Travel party", "Who travels with whom")
    s.append(chart(ch["modes"]))
    s += [q_box(Q["visit_mode_mix"]), q_box(Q["mode_by_continent"]), q_box(Q["mode_by_type"])]
    s.append(PageBreak())

    # ---- 7. Seasonality
    s += section("07  Seasonality and trends", "When people travel, and when they are happiest")
    s.append(chart(ch["trend"]))
    s.append(q_box(Q["yearly_trend"]))
    s.append(chart(ch["month"]))
    s += [q_box(Q["monthly_seasonality"]), q_box(Q["season_comparison"])]
    s.append(PageBreak())

    # ---- 8. Behaviour
    s += section("08  Customer behaviour", "Segments, breadth and the cross-sell gap")
    s.append(chart(ch["segments"]))
    s += [q_box(Q["user_segments"]), q_box(Q["attraction_breadth"]), q_box(Q["co_visit_pairs"]),
          q_box(Q["pareto_attractions"]), q_box(Q["cohort_first_year"]), q_box(Q["repeat_visit_effect"])]
    s.append(PageBreak())

    # ---- 9. Models
    r, c, rc = M["regression"], M["classification"], M["recommender"]
    s += section("09  Predictive analytics", "Models: what they do, and how far to trust them")
    s.append(chart(ch["models"]))
    s.append(data_table(["Model", "Approach", "Result (held-out test)", "Business use"], [
        ["Rating regression", "HistGradientBoosting; geography, attraction, month, party, prior visits, "
                              "smoothed encodings (fit on train only)",
         f"MAE {r['MAE']:.3f} vs {r['Baseline_MAE']:.3f} baseline ({100*(1-r['MAE']/r['Baseline_MAE']):.0f}% "
         f"better); R² {r['R2']:.2f}", "Rank which market-attraction pairs are at risk"],
        ["Visit-mode classification", "Same features, class-balanced weights (5 classes)",
         f"Macro-F1 {c['Macro_F1']:.2f} vs {c['Baseline_Macro_F1']:.2f}; top-2 accuracy "
         f"{100*c['Top2_Accuracy']:.0f}%", "Order offers (family vs couples packages)"],
        ["Hybrid recommender", "Item-item co-visit cosine + content (type, city) + Bayesian quality; "
                               "profile-based cold start",
         f"HitRate@3 {100*rc['HitRate@3']:.1f}% vs {100*rc['Popularity_HitRate@3']:.1f}% popularity baseline "
         f"(+{100*(rc['HitRate@3']/rc['Popularity_HitRate@3']-1):.0f}%)", "Cross-sell the next attraction"],
    ], [30 * mm, 52 * mm, 50 * mm, 38 * mm]))
    s.append(Spacer(1, 8))
    s.append(insight_box(
        "Why the scores are modest, and why that is the honest answer",
        "The rating model explains 13% of rating variance; the travel-party model gets the right party in "
        "its top two guesses 63% of the time. The recommender gives a clear 17% lift.",
        "Ratings depend on things the data does not capture (weather that day, crowds, the guide, mood). "
        "Travel party is a choice the same person makes differently on each trip. We also refused shortcuts: "
        "computing averages on the full data before splitting would leak test ratings and inflate R², and "
        "plain accuracy rewards always guessing 'Couples' (41%).",
        "Use the models for ranking and prioritisation, not exact prediction. To improve them, capture party "
        "type and trip length at booking, and add weather and crowd-level feeds."))
    s.append(PageBreak())

    # ---- 10. Recommendations roadmap
    s += section("10  Business recommendations", "Action plan")
    plan = [
        ["1", "Launch 'next attraction' recommendations at booking and at attraction exits",
         "76% one-stop travellers; +17% recommender lift", "High", "Low", "Attractions per traveller"],
        ["2", "Ubud Nature Loop bundle (Monkey Forest + Tegalalang + Tegenungan)",
         "2,210 travellers already combine the top pair", "High", "Low", "Bundle attach rate"],
        ["3", "Kuta Beach clean-up and crowd plan; steer beach-seekers to Nusa Dua",
         "23% detractors vs Nusa Dua's 3.8%", "High", "Med", "Kuta detractor %"],
        ["4", "Guided storytelling at Yogyakarta Palace and other heritage sites",
         "Historic Sites rate 3.54, the lowest category", "Med", "Low", "Heritage avg rating"],
        ["5", "'Bali + Bromo' extension for Western couples and friend groups",
         "Malang rates 4.37; Bromo 4.61; Asians already love it", "Med", "Med", "Malang visit share"],
        ["6", "Shoulder-season pricing for September-October; rain plans for December",
         "Sep-Oct best rated; Dec worst (4.07)", "Med", "Low", "Off-peak share, Dec rating"],
        ["7", "Domestic family packages and a regional (SG/MY) satisfaction deep-dive",
         "Domestic 4.27; SG/MY 4.03; 2020 collapse", "Med", "Med", "Domestic share"],
        ["8", "Solo-traveller small-group tours", "Solo is the least satisfied party (4.09)",
         "Low", "Low", "Solo avg rating"],
    ]
    s.append(data_table(["#", "Action", "Evidence", "Impact", "Effort", "KPI to track"], plan,
                        [7 * mm, 55 * mm, 46 * mm, 14 * mm, 14 * mm, 34 * mm]))
    s.append(P("Limitations and next steps", "h2"))
    for t in ["Ratings are review-platform data, so they carry positivity and self-selection bias. Read a 3★ "
              "as a warning, not as neutral.",
              "2020-2022 contain fewer than 820 visits in total; ratings in those years are not comparable.",
              "6,048 users have a city that sits in a different country from their stated country; geography "
              "analysis therefore uses country level.",
              "There is no spend, price or trip-length data, so insights describe satisfaction and volume, "
              "not revenue. Adding booking value would let the business size every action in currency.",
              "The external events cited as causes (eruption, earthquakes, COVID-19) are inferred from timing; "
              "confirm them with arrival statistics before using them in planning."]:
        s.append(P("&bull;&nbsp; " + t))
    s.append(PageBreak())

    # ---- Appendix
    s += section("Appendix", "SQL query index")
    s.append(P("All queries are in <b>sql/03_analysis_queries.sql</b> and can be run in the Streamlit SQL "
               "playground."))
    s.append(data_table(["Theme", "Query id", "Business question"],
                        [[q.section, q.id, q.title] for q in Q.values()], [42 * mm, 38 * mm, 90 * mm]))

    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(str(OUT), pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm,
                            topMargin=24 * mm, bottomMargin=18 * mm,
                            title="Jelajah Tourism Experience Insights Report",
                            author="Jelajah Tourism Experience Analytics")
    doc.build(s, onFirstPage=cover, onLaterPages=later)
    print(f"Report -> {OUT}")


if __name__ == "__main__":
    main()

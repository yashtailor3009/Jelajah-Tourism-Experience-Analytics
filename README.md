<p align="center">
  <img src="assets/logo_full.png" alt="Jelajah Tourism Experience Analytics" width="460">
</p>

<h1 align="center">Jelajah: Tourism Experience Analytics</h1>

<p align="center">
  <b>An end-to-end data project that turns 52,930 traveller reviews of Indonesian attractions into a clear business action plan.</b><br>
  SQL warehouse · Python preprocessing · Machine learning · Power BI model · Interactive Streamlit app
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white">
  <img alt="Streamlit" src="https://img.shields.io/badge/Streamlit-app-FF4B4B?logo=streamlit&logoColor=white">
  <img alt="SQLite" src="https://img.shields.io/badge/SQL-SQLite-003B57?logo=sqlite&logoColor=white">
  <img alt="scikit-learn" src="https://img.shields.io/badge/scikit--learn-models-F7931E?logo=scikitlearn&logoColor=white">
  <img alt="Plotly" src="https://img.shields.io/badge/Plotly-charts-3F4F75?logo=plotly&logoColor=white">
  <img alt="Power BI" src="https://img.shields.io/badge/Power%20BI-model-F2C811?logo=powerbi&logoColor=black">
  <img alt="Tests" src="https://img.shields.io/badge/tests-13%20cases-brightgreen">
</p>

<p align="center">
  <a href="#-quick-start"><b>Quick start</b></a> ·
  <a href="#-app-tour"><b>App tour</b></a> ·
  <a href="reports/Jelajah_Tourism_Insights_Report.pdf"><b>PDF report</b></a> ·
  <a href="presentation/Jelajah_Tourism_Analytics.pptx"><b>Presentation</b></a>
</p>

---

## Table of contents

1. [Overview](#-overview)
2. [Headline results](#-headline-results)
3. [App tour](#-app-tour)
4. [Key insights, with the reasons behind them](#-key-insights-with-the-reasons-behind-them)
5. [Architecture and data model](#-architecture-and-data-model)
6. [Data preprocessing](#-data-preprocessing)
7. [SQL analysis](#-sql-analysis)
8. [Machine learning](#-machine-learning)
9. [Quick start](#-quick-start)
10. [Project structure](#-project-structure)
11. [Testing](#-testing)
12. [Power BI](#-power-bi)
13. [Limitations and roadmap](#-limitations-and-roadmap)
14. [License and contact](#-license-and-contact)

---

## 🌏 Overview

*Jelajah* is the Indonesian word for **explore**. This project explores how travellers experience 30 attractions in **Bali, Yogyakarta and Malang** between 2013 and 2022, using ten raw Excel files covering transactions, users, attractions, and the geography behind them.

**The business questions**

| Question | How the project answers it |
|---|---|
| Who visits, and from where? | SQL geography queries, the *Source markets* page, a world map |
| Which attractions delight, and which disappoint? | A volume-vs-satisfaction quadrant, detractor rates, category analysis |
| When do people travel, and when are they happiest? | Seasonality and trend analysis with annotated external events |
| What drives a rating, and who travels with whom? | Rating regression and visit-mode classification |
| What should each traveller see next? | A hybrid recommender with plain-English reasons |

**What makes it different:** every insight is explained in a **What / Why / Action** structure (what happened, the most likely reason, and what the business should do). The same insight text flows from one SQL file into the app, the PDF report and the deck, to keep reporting consistent.

---

## 📊 Headline results

<table>
<tr>
<td align="center"><h3>52,930</h3>visits analysed<br><sub>33,530 travellers · 30 attractions</sub></td>
<td align="center"><h3>4.16 ★</h3>average rating<br><sub>79% of visits rated 4-5</sub></td>
<td align="center"><h3>+73</h3>net satisfaction<br><sub>% 4-5★ minus % 1-2★</sub></td>
<td align="center"><h3>48%</h3>of visits in 3 attractions<br><sub>Bali alone is 85%</sub></td>
<td align="center"><h3>76%</h3>see only one attraction<br><sub>the cross-sell gap</sub></td>
</tr>
</table>

---

## 🖥 App tour

The Streamlit app has **10 pages** with global filters (year, continent, travel party, destination, attraction type). Every dashboard number and chart responds to them.

### Overview: headline KPIs and the five things to know
<img src="presentation/_img/app_overview.png" alt="Overview page" width="100%">

### Source markets: where travellers come from and how satisfied they are
Explore geographic distributions and satisfaction by source market.

### Attractions: the volume-vs-satisfaction quadrant
<img src="presentation/_img/app_attractions.png" alt="Attractions page" width="100%">

<details>
<summary><b>More pages: Travellers, Seasonality, SQL insights, Predict, Recommendations, Data quality</b></summary>

### Travellers: travel party, loyalty and co-visit patterns
Explore traveller segments and shared attraction visits.

### Seasonality and trends
Explore monthly and yearly patterns in visits and ratings.

### SQL insights: 24 business questions with result, chart and reasoning
Browse the annotated query library.

### Predict a visit: expected rating and likely travel party
Use the regression and classification models.

### Recommendations: what each traveller should see next
<img src="presentation/_img/app_recommend.png" alt="Recommendations page" width="100%">

### Data quality: every issue found and how it was fixed
Inspect the preprocessing quality log.

</details>

### 💻 SQL playground: a live, read-only warehouse in the browser
Write any `SELECT` query, browse the schema, chart the result and download it as CSV. The connection is read-only, a single statement is enforced and write or DDL keywords are blocked, so users can experiment safely.

<img src="presentation/_img/app_sql.png" alt="SQL playground" width="100%">

---

## 💡 Key insights, with the reasons behind them

<table>
<tr>
<td width="50%"><img src="reports/_charts/quad.png" alt="Attraction quadrant"></td>
<td width="50%"><img src="reports/_charts/trend.png" alt="Yearly trend"></td>
</tr>
</table>

| # | Finding | Evidence | Most likely reason | Recommended action |
|---|---|---|---|---|
| 1 | **Demand is concentrated** | Top 3 attractions = 48% of visits; Bali = 85% | Top sites cluster in Bali's resort belt next to the only major international airport | Redistribute demand with recommendations and bundles |
| 2 | **Crowds cost satisfaction** | Ratings bottomed at 4.07 in the busiest years (2017-18) | Over-tourism: queues, litter and touts grow with volume at unmanaged sites | Add capacity management (timed entry, crowd alerts) |
| 3 | **Managed beats unmanaged** | Waterbom Bali 4.65 with 1.3% detractors vs Kuta Beach 3.42 with 23.1% | Operators control capacity, cleanliness and staff; public beaches cannot | Clean-up and crowd plan for Kuta; steer beach-seekers to Nusa Dua |
| 4 | **One-stop travellers** | 76% review a single attraction | Short trips anchored on one icon; nothing suggests the next stop | Next-attraction recommendations; Ubud Nature Loop bundle |
| 5 | **Hidden gems** | Malang rates 4.37 (highest) with 1.6% of visits | Hard to reach and barely marketed; low crowds are part of the appeal | Market a "Bali + Bromo" extension |
| 6 | **Golden window** | Sep-Oct best rated (4.22-4.23); December worst (4.07) | Dry weather past the peak vs monsoon plus holiday crowds | Shoulder-season pricing; rain plans for December |
| 7 | **Market risk** | Australia = 25% of visits; 2020 visits fell 91% | Cheap short-haul flights and total exposure to border closures | Grow domestic travel, the happiest segment (4.27) |

> **Reading the causes carefully:** events such as the 2017 Mount Agung eruption, the 2018 Lombok earthquakes and COVID-19 are inferred from timing. Confirm them with official arrival statistics before using them in planning.

---

## 🏗 Architecture and data model

```mermaid
flowchart TD
    A[Raw Excel files] --> B[Python preprocessing]
    B --> C[Cleaned CSV star schema]
    C --> D[SQLite warehouse]
    D --> E[SQL analysis]
    C --> F[Machine learning models]
    C --> G[Power BI build pack]
    E --> H[Streamlit dashboard]
    F --> H
    E --> I[PDF report and presentation]
```

The warehouse contains `fact_visit`, nine dimensions, indexes and the `vw_visit` analysis view. See [schema DDL](sql/01_schema.sql) for the exact relationships.

**Tech stack**

| Layer | Tools |
|---|---|
| Data processing | Python, pandas, openpyxl |
| Storage and analysis | SQLite, SQL (CTEs, window functions, cohorts, market basket) |
| Machine learning | scikit-learn (HistGradientBoosting, cosine similarity), joblib |
| Visualisation | Plotly, Matplotlib, Power BI (DAX), Streamlit |
| Reporting | ReportLab (PDF), PptxGenJS (PowerPoint) |
| Quality | pytest |

---

## 🧹 Data preprocessing

Profiling found issues that would have produced **wrong insights** if left untreated. Every fix is logged in `data/processed/data_quality_log.csv` and shown on the app's *Data quality* page.

| Issue | Rows | Fix |
|---|---|---|
| `Item.AttractionCityId` 1, 2, 3 points to **Cameroon** in `City.xlsx` (CityId 1 = Douala) | 30 | Remapped to Bali, Malang and Yogyakarta; the addresses prove Indonesia |
| `Updated_Item.xlsx` adds synthetic placeholder attractions with zero visits | 1,668 | Excluded; the real 30-attraction catalogue is used |
| User continent / region contradicts the user's country | 20 / 1 | Rebuilt from the Country → Region → Continent hierarchy |
| User's city sits in a different country | 6,048 | Flagged; geography analysed at country level |
| Same user, attraction and month repeated | 5,142 | Kept as distinct transaction IDs and flagged `IsRepeatVisit` |
| Missing user city / city name and `-` placeholders | 4 / 1 / 4 | Set to `Unknown` |

**Engineered features:** `Season` (Indonesian dry Apr-Oct / wet Nov-Mar), `Quarter`, `VisitDate`, `IsRepeatVisit`, `IsCovidPeriod`, `RatingBand`, traveller segment (one-time / occasional / loyal), prior-visit count, and train-only smoothed target encodings for the models.

---

## 🧮 SQL analysis

| File | Purpose |
|---|---|
| [`sql/01_schema.sql`](sql/01_schema.sql) | Star-schema DDL: 1 fact table, 9 dimensions, indexes and the `vw_visit` analysis view |
| [`sql/02_data_cleaning.sql`](sql/02_data_cleaning.sql) | Cleaning rules in SQL plus a quality gate whose checks must all return zero |
| [`sql/03_analysis_queries.sql`](sql/03_analysis_queries.sql) | **24 annotated business queries** across 7 themes |

Each query carries `@insight`, `@why` and `@action` annotations that the app and the report read directly. Example, the market-basket query behind the *Ubud Nature Loop* recommendation:

```sql
-- Which attractions are visited by the same traveller?
WITH ua AS (SELECT DISTINCT UserId, Attraction FROM vw_visit)
SELECT  a.Attraction  AS attraction_a,
        b.Attraction  AS attraction_b,
        COUNT(*)      AS shared_travellers
FROM ua a
JOIN ua b ON a.UserId = b.UserId AND a.Attraction < b.Attraction
GROUP BY a.Attraction, b.Attraction
ORDER BY shared_travellers DESC
LIMIT 10;
-- Result: Monkey Forest + Tegalalang Rice Terrace = 2,210 shared travellers
```

Techniques covered: CTEs · `RANK` / `DENSE_RANK` / `LAG` · running totals and Pareto analysis · cohort return rates · self-joins · conditional aggregation · data-quality assertions.

---

## 🤖 Machine learning

<img src="reports/_charts/models.png" alt="Model results versus baselines" width="80%">

| Model | Approach | Result (held-out test) | Naive baseline |
|---|---|---|---|
| **Rating regression** | HistGradientBoosting | MAE 0.709, R² 0.13 | MAE 0.759 (predict the mean) |
| **Visit-mode classification** (5 classes) | HistGradientBoosting, balanced classes | Macro-F1 0.29, top-2 accuracy 63% | Macro-F1 0.12 (always "Couples") |
| **Hybrid recommender** | Item-item co-visit CF + content + Bayesian quality, with a profile-based cold start | HitRate@3 **65.4%** | 55.8% (most popular), a 17% lift |

**No data leakage:** every target-based feature is learned on the training split only. The modest regression score is the honest result, because ratings depend on weather, crowds and mood, none of which are in the data.

---

## 🚀 Quick start

**Requirements:** Python 3.10+ (original project documentation reports testing on 3.12; dependencies were installed successfully on Python 3.14.7 locally).

```bash
# 1. Clone and enter the project
git clone https://github.com/yashtailor3009/Jelajah-Tourism-Experience-Analytics.git
cd Jelajah-Tourism-Experience-Analytics

# 2. (Optional) create a virtual environment
python3 -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate

# 3. Install dependencies
python -m pip install -r requirements.txt

# 4. Rebuild everything: clean data → SQL warehouse → models → PDF report → tests
python run_all.py

# 5. Launch the app
python -m streamlit run app/streamlit_app.py                      # opens http://localhost:8501
```

The app **bootstraps itself**: if the database or models are missing, it rebuilds them on first launch.

**Deploy for free on Streamlit Community Cloud:** push the repo to GitHub, choose *New app*, and set the main file to `app/streamlit_app.py`.

<details>
<summary><b>Run individual steps</b></summary>

```bash
python scripts/build_database.py    # clean data, write CSV star schema and tourism.db
python scripts/train_models.py      # train + evaluate models, write models/model_metrics.json
python scripts/generate_report.py   # build reports/Jelajah_Tourism_Insights_Report.pdf
```

To rebuild the PowerPoint deck, export the deck data and use Node.js (`npm install pptxgenjs`, then `node presentation/build_deck.js`). The finished `.pptx` is already included.

</details>

---

## 📁 Project structure

```
Jelajah-Tourism-Experience-Analytics/
├── app/                          Streamlit application
│   ├── streamlit_app.py          entry point: navigation, filters, routing
│   ├── ui.py                     CSS theme and reusable components
│   ├── data.py                   cached loaders; auto-builds missing artefacts
│   └── views/                    one module per page
├── src/                          reusable Python package
│   ├── config.py                 paths, brand palette, business constants
│   ├── data_loader.py            raw Excel I/O
│   ├── preprocessing.py          cleaning, validation, feature engineering
│   ├── database.py               SQLite build + read-only query guard
│   ├── sql_library.py            parses the annotated SQL file
│   ├── analytics.py              filter-aware KPIs and aggregations
│   ├── charts.py                 Plotly chart factory (app)
│   ├── static_charts.py          Matplotlib charts (PDF)
│   ├── ml_models.py              rating regressor + visit-mode classifier
│   └── recommender.py            hybrid recommender
├── sql/                          01 schema · 02 cleaning · 03 analysis
├── scripts/                      build_database · train_models · generate_report
├── data/
│   ├── raw/                      the 10 original Excel files
│   └── processed/                cleaned CSV star schema + tourism.db
├── models/                       trained models + metrics
├── powerbi/                      build guide, DAX measures, theme
├── reports/                      PDF insights report
├── presentation/                 PowerPoint deck + build script
├── .streamlit/                   Streamlit configuration
├── assets/                       logo files and brand font
├── tests/                        pytest suite
├── requirements.txt              Python dependencies
├── README.md                     Project documentation
├── .gitignore                    Git exclusions
└── run_all.py                    one-command rebuild
```

---

## ✅ Testing

```bash
pytest -q        # 13 tests
```

The suite guards the things that would silently corrupt the analysis: cleaning rules and repeat-visit flags, **SQL-playground safety** (writes and multi-statements are blocked), the data-quality gate, headline numbers against the source, every annotated query in the library, KPI maths, filter logic and **leakage protection** in the feature builder.

---

## 📈 Power BI

A complete build pack lives in [`powerbi/`](powerbi/):

| File | What it gives you |
|---|---|
| [`PowerBI_Dashboard_Guide.md`](powerbi/PowerBI_Dashboard_Guide.md) | Step-by-step build of a 4-page report: load, relationships, visuals, drill-through, bookmarks and a validation checklist |
| [`DAX_Measures.dax`](powerbi/DAX_Measures.dax) | 25+ measures (net satisfaction, YoY, Pareto, quadrant label, dynamic headline), the date table and the segment column |
| [`Jelajah_PowerBI_Theme.json`](powerbi/Jelajah_PowerBI_Theme.json) | Brand colours and card styling that match the logo and the app |
| `data/processed/*.csv` | The cleaned star schema to import |

The measures are designed to mirror the SQL definitions; use the validation checklist to verify consistency across Power BI, SQL and Streamlit.

---

## 🚧 Limitations and roadmap

**Limitations**

- Review data carries positivity and self-selection bias, so a 3★ rating should be read as a warning rather than as neutral.
- 2020-2022 contain fewer than 820 visits in total; ratings in those years are not comparable with earlier years.
- There is no spend, price or trip-length data, so insights describe satisfaction and volume rather than revenue.
- External causes (eruption, earthquakes, COVID-19) are inferred from timing.

**Roadmap**

- [ ] Add booking value and trip length to size every action in currency
- [ ] Add weather and crowd-level feeds to improve the rating model
- [ ] Add review text and sentiment analysis to explain *why* a visit scored low
- [ ] Containerise with Docker and add a CI workflow for the tests
- [ ] Add a time-series forecast of monthly demand

---

## 📄 License and contact

No license file is currently included in the repository. Dataset reuse is subject to the original data provider’s terms.

**Author:** Yash Tailor · [GitHub](https://github.com/yashtailor3009) · [Portfolio](https://yashtailor3009.github.io/Portfolio/)

If this project helped you, consider giving it a ⭐.

<p align="center">
  <img src="assets/logo_full.png" alt="Jelajah" width="260">
</p>
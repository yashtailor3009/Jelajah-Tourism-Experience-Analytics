<p align="center"><img src="assets/logo_full.png" alt="Jelajah Tourism Experience Analytics" width="460"></p>

# Jelajah: Tourism Experience Analytics

*Jelajah* means "explore" in Indonesian. This project turns 52,930 traveller reviews of 30 attractions in
Bali, Yogyakarta and Malang (2013-2022) into business decisions. It covers SQL analysis, data preprocessing,
machine learning, a Power BI model, an interactive Streamlit app with a live SQL playground, a PDF insights
report and a presentation deck.

---

## Quick start

```bash
pip install -r requirements.txt
python run_all.py                      # clean data → SQL warehouse → models → PDF → tests
streamlit run app/streamlit_app.py     # open http://localhost:8501
```

The app also bootstraps itself: if the database or models are missing, it rebuilds them on first launch,
so it can be deployed to Streamlit Community Cloud as-is (main file: `app/streamlit_app.py`).

To rebuild the deck (optional, needs Node.js and `npm install pptxgenjs`), export the deck data and run
`node presentation/build_deck.js`. The finished `.pptx` is already included.

---

## Deliverables

| Requirement | Where |
|---|---|
| **SQL file and SQL analysis** | `sql/01_schema.sql` (star schema DDL), `sql/02_data_cleaning.sql` (cleaning rules + quality gate), `sql/03_analysis_queries.sql` (24 annotated business queries) |
| **Data preprocessing** | `src/preprocessing.py`, with the log in `data/processed/data_quality_log.csv` |
| **Power BI visualisation** | `powerbi/PowerBI_Dashboard_Guide.md`, `powerbi/DAX_Measures.dax`, `powerbi/Jelajah_PowerBI_Theme.json`, data in `data/processed/*.csv` |
| **Streamlit app + SQL live playground** | `app/` (10 pages) |
| **Business intelligence insights (PDF)** | `reports/Jelajah_Tourism_Insights_Report.pdf` |
| **Presentation** | `presentation/Jelajah_Tourism_Analytics.pptx` (18 slides with speaker notes) |
| **Logo** | `assets/logo_*.svg / .png` |
| **ML: regression, classification, recommendation** | `src/ml_models.py`, `src/recommender.py`, `models/` |

---

## Project structure

```
jelajah/
├── app/                      Streamlit application
│   ├── streamlit_app.py      entry point: navigation, filters, routing
│   ├── ui.py                 CSS theme + reusable components (hero, KPI tile, insight block)
│   ├── data.py               cached loaders; auto-builds missing artefacts
│   └── views/                one module per page (render(df, full))
├── src/                      reusable Python package
│   ├── config.py             paths, brand palette, business constants
│   ├── data_loader.py        raw Excel I/O
│   ├── preprocessing.py      cleaning, validation, feature engineering
│   ├── database.py           SQLite build + read-only query guard
│   ├── sql_library.py        parses the annotated SQL file
│   ├── analytics.py          filter-aware KPIs and aggregations
│   ├── charts.py             Plotly chart factory (app)
│   ├── static_charts.py      Matplotlib charts (PDF)
│   ├── ml_models.py          rating regressor + visit-mode classifier
│   └── recommender.py        hybrid recommender
├── sql/                      01 schema, 02 cleaning, 03 analysis
├── scripts/                  build_database, train_models, generate_report
├── data/raw/                 the 10 original Excel files
├── data/processed/           cleaned CSV star schema + tourism.db
├── models/                   trained models + metrics.json
├── powerbi/                  guide, DAX, theme
├── reports/                  PDF insights report
├── presentation/             PowerPoint deck + build script
├── tests/                    pytest suite (13 tests)
└── run_all.py                one-command rebuild
```

---

## Data preprocessing: issues found and fixed

| Issue | Rows | Fix |
|---|---|---|
| `Item.AttractionCityId` 1/2/3 points to **Cameroon** in City.xlsx | 30 | Remapped to Bali (3013), Malang (3156), Yogyakarta (3296); the addresses prove Indonesia |
| `Updated_Item.xlsx` synthetic placeholder attractions, 0 visits | 1,668 | Excluded; the real 30-row catalogue is used |
| User continent / region contradicts country | 20 / 1 | Rebuilt from Country → Region → Continent |
| User city lies in another country | 6,048 | Flagged; geography analysed at country level |
| Same user + attraction + month repeated | 5,142 | Kept (distinct ids) and flagged `IsRepeatVisit` |
| Missing user city / city name, "-" placeholders | 4 / 1 / 4 | Set to Unknown |

Engineered features: `Season` (Indonesian dry Apr-Oct / wet Nov-Mar), `Quarter`, `VisitDate`,
`IsRepeatVisit`, `IsCovidPeriod`, `RatingBand`, `UserSegment`, `UserPriorVisits` and train-only smoothed
target encodings.

---

## SQL

* **Star schema**: `fact_visit` plus 9 dimensions, indexes, and the `vw_visit` analysis view.
* **24 business queries** across 7 themes: executive KPIs, geography, attractions, travel party,
  seasonality, behaviour and advanced analytics. Techniques used: CTEs; window functions (`RANK`,
  `DENSE_RANK`, `LAG`, running `SUM() OVER`); Pareto; cohort return rates; market-basket self-joins;
  conditional aggregation.
* Each query carries `@insight / @why / @action` annotations. The Streamlit *SQL insights* page and the PDF
  report read them directly, so there is one source of truth.
* **SQL playground** safety: the SQLite connection opens in read-only mode, a single statement is enforced,
  write/DDL keywords are blocked, and results are capped at 5,000 rows.

---

## Key insights (with root causes)

1. **Concentrated demand.** The top 3 attractions take 48% of visits and Bali takes 85%. All top sites are in
   Bali's resort belt, next to the only major international airport.
2. **Crowds cost satisfaction.** Ratings hit their low (4.07) in the busiest years, 2017-18, and Kuta Beach has
   23% detractors. This points to over-tourism at unmanaged public sites.
3. **Managed beats unmanaged.** Waterbom Bali holds 4.57-4.70 every year (1.3% detractors), while beaches
   average 3.85. Operators control capacity and cleanliness; public beaches cannot.
4. **One-stop travellers.** 76% of travellers review a single attraction. Nothing prompts the next stop,
   which makes cross-selling the biggest lever.
5. **Hidden gems.** Malang has the highest rating (4.37) but only 1.6% of visits. It is hard to reach and
   under-marketed.
6. **Seasonality.** September-October is the "golden window" (dry, past the peak, best ratings), while
   December combines rain, holiday crowds and the lowest rating.
7. **Market risk.** Australia is 25% of visits, and visits fell 91% in 2020. Domestic travellers are the
   happiest segment (4.27) and act as a hedge.

---

## Machine learning (held-out test set)

| Model | Result | Baseline |
|---|---|---|
| Rating regression (HistGradientBoosting) | MAE 0.709, R² 0.13 | MAE 0.759 (predict mean) |
| Visit-mode classification (5 classes, balanced) | Macro-F1 0.29, top-2 accuracy 63% | Macro-F1 0.12 (always "Couples") |
| Hybrid recommender (co-visit CF + content + quality) | HitRate@3 65.4% | 55.8% (most popular) |

All target-based features are learned on the training split only, so there is no leakage. The modest
regression score is the honest result: ratings depend on weather, crowds and mood, none of which are in
the data.

---

## Coding standards

Modular package (`src/`) with a separation of I/O, cleaning, storage, analytics, charts and models. Every
public function has a docstring. Config is centralised. Cleaning functions are pure and the pipeline is
reproducible. SQL is annotated. The pytest suite covers cleaning rules, SQL safety, the quality gate, KPIs
and leakage.

## Limitations

Review data carries positivity and self-selection bias. 2020-22 has fewer than 820 visits. There is no
spend or price data. External events (eruption, earthquakes, COVID-19) are inferred from timing.

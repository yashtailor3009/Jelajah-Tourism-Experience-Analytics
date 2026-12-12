# Power BI Dashboard: Build Guide

This guide builds the 4-page Jelajah Power BI report from the cleaned star schema in about 45 minutes.
Every measure mirrors the SQL file, so Power BI, SQL and Streamlit always show the same numbers.

**Files you need**

| File | Purpose |
|---|---|
| `data/processed/*.csv` | Cleaned star schema (created by `python scripts/build_database.py`) |
| `powerbi/DAX_Measures.dax` | All measures, the date table and the segment column |
| `powerbi/Jelajah_PowerBI_Theme.json` | Brand colours matching the logo and app |
| `assets/logo_full.png` | Logo for the report header |

---

## Step 1: Load the data

1. **Home → Get data → Text/CSV** and load these files from `data/processed/`:
   `fact_visit`, `dim_user`, `dim_attraction`, `dim_attraction_type`, `dim_visit_mode`,
   `dim_country`, `dim_region`, `dim_continent`.
   (`dim_city` is optional. City names are messy in the source, so the analysis runs at country level.)
2. In **Power Query**, check the types:
   `fact_visit[VisitDate]` is **Date**; all `*Id` columns are **Whole number**; `Rating` is **Whole number**.
3. **Close & Apply**.

> Alternative: connect directly to `data/processed/tourism.db` with an ODBC SQLite driver and import
> the same tables (or the `vw_visit` view for a quick flat model).

## Step 2: Model the relationships (snowflake schema)

Go to **Model view** and create these relationships, all *Many-to-one, single direction*:

```
fact_visit[UserId]        →  dim_user[UserId]
fact_visit[AttractionId]  →  dim_attraction[AttractionId]
fact_visit[VisitMode]     →  dim_visit_mode[VisitModeId]
fact_visit[VisitDate]     →  dim_date[Date]                  (after Step 3)
dim_user[CountryId]       →  dim_country[CountryId]
dim_country[RegionId]     →  dim_region[RegionId]
dim_region[ContinentId]   →  dim_continent[ContinentId]
dim_attraction[AttractionTypeId] → dim_attraction_type[AttractionTypeId]
```

Do **not** relate `dim_user[RegionId]` or `dim_user[ContinentId]` directly. That would create ambiguous
paths; the Country → Region → Continent chain already covers them. Hide all `*Id` columns from
report view.

## Step 3: Date table and measures

1. **Modeling → New table** and paste the `dim_date` definition from the bottom of `DAX_Measures.dax`.
   Mark it as a date table, and sort `Month` by `Month No`.
2. Create an empty table `_Measures` (**Home → Enter data → OK**) and add every measure in
   `DAX_Measures.dax`. Apply the format strings given in the comments.
3. Add the `Traveller Segment` calculated column to `fact_visit`.

## Step 4: Apply the theme

**View → Themes → Browse for themes → `Jelajah_PowerBI_Theme.json`**. The page background becomes mist
(#EEF4F3) and visuals become white cards with lagoon / marigold / terrace colours.

---

## Step 5: Build the pages

Canvas: 16:9 (1280 × 720). Put the logo top-left and a **Headline Text** card (dynamic text) top-right on
every page. Add a slicer panel on the left: **Year** (between slider), **Continent**, **VisitMode**,
**AttractionCityName**, **AttractionType**. Use **View → Sync slicers** to sync them across all pages.

### Page 1: Executive overview
| Visual | Fields | Formatting / insight |
|---|---|---|
| 5 KPI cards | Total Visits, Unique Travellers, Avg Rating, Net Satisfaction, Detractor % | Callout 28pt; add `Rating vs Overall` as a reference label |
| Line + clustered column | X: dim_date[Year]; columns: Total Visits; line: Avg Rating | Title: "Ratings dipped when crowds peaked". Add **text annotations** for 2017 (Mt Agung eruption), 2018 (Lombok earthquakes) and 2020 (COVID-19) |
| Column chart | X: Rating; Y: Total Visits; data labels as % of total | Colour 1-2★ red, 3★ grey, 4-5★ teal |
| Smart narrative | Auto summary | Shows the main movement when filters change |

### Page 2: Source markets
| Visual | Fields | Formatting / insight |
|---|---|---|
| Filled map | Location: dim_country[Country]; colour saturation: Total Visits | Tooltip: Avg Rating, Visit Share % |
| Treemap | Group: Continent → Region; values: Total Visits | Drill-down enabled |
| Bar chart (top 12) | Country × Avg Rating; Top N filter = 12 by Total Visits | Bar colour **fx → field value → Rating Colour**; constant line at Avg Rating (All) |
| 100% stacked bar | Axis: Continent; legend: VisitMode; values: Total Visits | Shows Europe = couples, Oceania = families |

### Page 3: Attraction performance
| Visual | Fields | Formatting / insight |
|---|---|---|
| Scatter | X: Total Visits (log scale); Y: Avg Rating; size: Total Visits; details: Attraction; legend: AttractionCityName | Add X and Y **average lines** (Analytics pane). Colour by `Attraction Quadrant` for a second view |
| Table | Attraction, Type, City, Total Visits, Avg Rating, Detractor %, Attraction Rank (Visits) | Conditional formatting: data bars on Visits, red→teal background scale on Detractor % |
| Bar chart | AttractionType × Avg Rating | Sort descending; constant line at overall average |
| Line + column (Pareto) | Attraction × Total Visits + Cumulative Visit % | Shows 3 attractions = 48% of demand |

### Page 4: Travellers and seasonality
| Visual | Fields | Formatting / insight |
|---|---|---|
| Donut | VisitMode × Total Visits | Detail labels: category + % |
| Line + column | dim_date[Month] × Total Visits and Avg Rating | Colour columns by dim_date[Season]; annotate Sep-Oct "golden window" |
| Matrix heatmap | Rows: Year; columns: Month; values: Total Visits | Background colour scale for a visit calendar |
| Clustered column | Traveller Segment × Unique Travellers and Total Visits | Loyal 5.6% of travellers = 19.5% of visits |
| KPI card | Single-attraction Travellers % | 76%: the cross-sell gap |

## Step 6: Interactivity and polish

* **Drill-through page** "Attraction detail": drill-through field `Attraction`; show KPIs, rating
  distribution and top source countries. Right-click any attraction → Drill through.
* **Report-page tooltips**: a small tooltip page (Avg Rating, Detractor %, top VisitMode) assigned to the
  scatter and map.
* **Bookmarks + buttons**: "Show insights" toggles a text box with the What / Why / Action for each page
  (copy the text from the PDF report).
* **Edit interactions**: make the KPI cards *filter* (not highlight) when other visuals are clicked.
* Turn off gridlines and visual borders where the theme already provides card borders.
* Save as `Jelajah_Tourism_Dashboard.pbix`, then **Publish** to the Power BI Service if required.

## Validation checklist (should match SQL)

| Check | Expected |
|---|---|
| Total Visits | 52,930 |
| Unique Travellers | 33,530 |
| Avg Rating | 4.16 |
| Net Satisfaction | +73 |
| Kuta Beach Detractor % | 23.1% |
| Visits 2016 | 12,823 |
| Australia Visit Share % | 25.2% |

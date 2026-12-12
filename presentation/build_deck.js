/**
 * build_deck.js — Jelajah Tourism Experience Analytics presentation
 * ------------------------------------------------------------------
 * Builds presentation/Jelajah_Tourism_Analytics.pptx with native (editable)
 * PowerPoint charts. Data comes from /tmp/deckdata.json, exported from the
 * SQL query library so the deck matches the SQL, the report and the app.
 *
 *   node presentation/build_deck.js
 */
const path = require("path");
const pptxgen = require("pptxgenjs");
const { applyTheme } = require("/mnt/skills/public/pptx/scripts/apply_theme.js");
const D = require("/tmp/deckdata.json");

const ROOT = path.resolve(__dirname, "..");
const IMG = (p) => path.join(ROOT, p);
const OUT = path.join(__dirname, "Jelajah_Tourism_Analytics.pptx");

const HEX = { ink: "13293D", lagoon: "0B7A75", marigold: "F2A541", terrace: "7BA05B",
  lava: "E4572E", mist: "EEF4F3", slate: "5B6B7A", line: "D8E4E2", sea: "5FB3A6", steel: "3D5A80" };

const THEME = {
  name: "Jelajah", headFontFace: "Calibri", bodyFontFace: "Calibri",
  colors: { dk1: HEX.ink, lt1: "FFFFFF", dk2: HEX.slate, lt2: HEX.mist,
    accent1: HEX.lagoon, accent2: HEX.marigold, accent3: HEX.terrace, accent4: HEX.lava,
    accent5: HEX.steel, accent6: "9C6644", hlink: HEX.lagoon, folHlink: HEX.steel },
};

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";                  // 13.33 x 7.5 in
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "Jelajah Tourism Experience Analytics";
pres.author = "Jelajah Analytics";
const C = pres.SchemeColor;

// ------------------------------------------------------------------ layouts
pres.defineSlideMaster({
  title: "TITLE_DARK", background: { color: HEX.ink },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.9, w: 7.6, h: 1.8,
        fontSize: 44, bold: true, color: C.background1, valign: "top", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 4.8, w: 7.0, h: 1.0,
        fontSize: 18, color: "CFE7E4", valign: "top", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "CONTENT", background: { color: "FFFFFF" },
  margin: [0.5, 0.6, 0.6, 0.6],
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.85,
        fontSize: 30, bold: true, color: C.text1, valign: "middle", margin: 0 }, text: "" } },
    { image: { x: 12.3, y: 6.85, w: 0.42, h: 0.42, path: IMG("assets/logo_icon.png") } },
  ],
  slideNumber: { x: 11.75, y: 6.9, w: 0.5, h: 0.3, fontSize: 10, color: HEX.slate },
});
pres.defineSlideMaster({
  title: "CLOSING_DARK", background: { color: HEX.ink },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 0.6, w: 11.7, h: 1.0,
        fontSize: 36, bold: true, color: C.background1, margin: 0 }, text: "" } },
  ],
});

// ------------------------------------------------------------------ helpers
const shadow = () => ({ type: "outer", color: "000000", opacity: 0.08, blur: 6, offset: 2, angle: 90 });
const chartBase = (extra = {}) => Object.assign({
  catAxisLabelColor: HEX.slate, valAxisLabelColor: HEX.slate, catAxisLabelFontSize: 11,
  valAxisLabelFontSize: 10, catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
  dataLabelFontFace: "+mn-lt", dataLabelFontSize: 10, dataLabelColor: HEX.ink,
  titleFontFace: "+mn-lt", legendFontFace: "+mn-lt", legendFontSize: 11,
  valGridLine: { color: "E3ECEB", size: 0.75 }, catGridLine: { style: "none" },
  showLegend: false, titleColor: HEX.ink, titleFontSize: 13,
}, extra);

function addTitle(slide, text) { slide.addText(text, { placeholder: "title" }); }

/** Small caption under a title: the "so what" line. */
function lede(slide, text, y = 1.18) {
  slide.addText(text, { x: 0.6, y, w: 12.1, h: 0.45, fontSize: 15, color: C.text2, margin: 0,
    isTextBox: true, objectName: "lede" });
}

/** Big-number callout: number, label, optional note. */
function stat(slide, x, y, w, num, label, color = C.accent1, note = "") {
  slide.addText(num, { x, y, w, h: 0.9, fontSize: 44, bold: true, color, margin: 0, isTextBox: true,
    objectName: `stat ${label}` });
  slide.addText(label, { x, y: y + 0.9, w, h: 0.4, fontSize: 14, bold: true, color: C.text1,
    margin: 0, isTextBox: true });
  if (note) slide.addText(note, { x, y: y + 1.28, w, h: 0.7, fontSize: 12, color: C.text2,
    margin: 0, valign: "top", isTextBox: true });
}

/** Card with a coloured sun-disc marker (the deck's motif, taken from the logo). */
function card(slide, x, y, w, h, head, body, dot = C.accent2) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.12,
    fill: { color: C.background2 }, line: { color: C.background2 }, objectName: `card ${head}` });
  slide.addShape(pres.shapes.OVAL, { x: x + 0.25, y: y + 0.27, w: 0.26, h: 0.26,
    fill: { color: dot }, line: { color: dot } });
  slide.addText(head, { x: x + 0.65, y: y + 0.18, w: w - 0.85, h: 0.45, fontSize: 15, bold: true,
    color: C.text1, margin: 0, valign: "middle", isTextBox: true });
  slide.addText(body, { x: x + 0.25, y: y + 0.7, w: w - 0.5, h: h - 0.85, fontSize: 13,
    color: C.text1, margin: 0, valign: "top", isTextBox: true, paraSpaceAfter: 4 });
}

/** What / Why / Action strip. */
function wwa(slide, x, y, w, what, why, action) {
  const rows = [["What", what, "D4ECE9", "085F5B"], ["Why", why, "FCE9C9", "8A5A0B"],
    ["Action", action, "E2EED7", "3F5E26"]];
  rows.forEach(([tag, txt, bg, fg], i) => {
    const yy = y + i * 0.95;
    slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: yy + 0.08, w: 0.95, h: 0.36,
      rectRadius: 0.18, fill: { color: bg }, line: { color: bg } });
    slide.addText(tag, { x, y: yy + 0.08, w: 0.95, h: 0.36, fontSize: 11, bold: true, color: fg,
      align: "center", valign: "middle", margin: 0, isTextBox: true });
    slide.addText(txt, { x: x + 1.1, y: yy, w: w - 1.1, h: 0.9, fontSize: 13, color: C.text1,
      valign: "top", margin: 0, isTextBox: true });
  });
}

const R = D.R, M = D.M;
const pct = (v) => `${Number(v).toFixed(1)}%`;

// ================================================================== 1. TITLE
pres.addSection({ title: "Introduction" });
let s = pres.addSlide({ masterName: "TITLE_DARK", sectionTitle: "Introduction" });
s.addShape(pres.shapes.OVAL, { x: 8.4, y: -1.6, w: 7.2, h: 7.2, fill: { color: C.accent1 },
  line: { color: C.accent1 }, objectName: "lagoon disc" });
s.addShape(pres.shapes.OVAL, { x: 9.9, y: 0.9, w: 1.5, h: 1.5, fill: { color: C.accent2 },
  line: { color: C.accent2 }, objectName: "sun disc" });
s.addImage({ path: IMG("assets/logo_full_dark.png"), x: 0.8, y: 0.8, w: 4.6, h: 1.21 });
s.addText("Tourism Experience Analytics", { placeholder: "title" });
s.addText("What 52,930 reviews reveal about Bali, Yogyakarta and Malang, and what to do next",
  { placeholder: "body" });
s.addText("SQL  |  Data preprocessing  |  Machine learning  |  Power BI  |  Streamlit",
  { x: 0.8, y: 6.6, w: 8, h: 0.4, fontSize: 12, color: "9FD3CC", margin: 0, isTextBox: true });
s.addNotes("Introduce the project: an end-to-end analytics build on 10 tourism datasets covering 30 attractions in Indonesia. Jelajah means 'explore' in Indonesian; the logo is a Balinese split gate with data bars as the path.");

// ================================================================== 2. EXEC SUMMARY
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Introduction" });
addTitle(s, "Strong product, fragile demand");
lede(s, "The experience is good. The risk is how demand is distributed.");
const k = Object.fromEntries(Object.entries(R.kpi_overview).map(([a, b]) => [a, b[0]]));
stat(s, 0.6, 1.95, 2.9, Number(k.total_visits).toLocaleString("en-US"), "visits analysed", C.accent1,
  `${Number(k.unique_travellers).toLocaleString("en-US")} travellers, 30 attractions, 2013-2022`);
stat(s, 3.65, 1.95, 2.9, `${Number(k.avg_rating).toFixed(2)}★`, "average rating", C.accent1,
  `${k.pct_promoters}% of visits rated 4-5 stars`);
stat(s, 6.7, 1.95, 2.9, "48%", "of visits go to 3 attractions", C.accent4, "Bali alone takes 85% of demand");
stat(s, 9.75, 1.95, 2.9, "76%", "see only one attraction", C.accent4, "The biggest untapped cross-sell");
card(s, 0.6, 4.35, 3.9, 2.2, "Crowds cost satisfaction",
  "Ratings hit their low (4.07) in the busiest years, 2017-18. Kuta Beach has 23% detractors.");
card(s, 4.72, 4.35, 3.9, 2.2, "Managed experiences win",
  "Waterbom Bali holds 4.6-4.7 every year; free public beaches trail at 3.85.", C.accent1);
card(s, 8.83, 4.35, 3.9, 2.2, "Gems hide outside Bali",
  "Malang has the highest rating (4.37) but only 1.6% of visits.", C.accent3);
s.addNotes("Headline: four in five visits are rated 4-5 stars, so the product works. The problem is concentration: three attractions take almost half of demand, and satisfaction falls when they get crowded. Most travellers stop after one attraction.");

// ================================================================== 3. APPROACH
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Introduction" });
addTitle(s, "From 10 raw Excel files to decisions");
lede(s, "One reproducible pipeline feeds the SQL, the Power BI model, the app, this deck and the report.");
const steps = [["Ingest", "10 Excel files", "pandas"], ["Clean", "15 quality checks, all logged", "Python + SQL"],
  ["Model", "Star schema, 1 fact + 9 dims", "SQLite DDL"], ["Analyse", "24 annotated SQL queries", "CTEs, windows"],
  ["Predict", "Rating, party, recommender", "scikit-learn"], ["Deliver", "App, Power BI, report, deck", "Streamlit"]];
steps.forEach(([h, b, t], i) => {
  const x = 0.6 + i * 2.07;
  s.addShape(pres.shapes.OVAL, { x: x + 0.55, y: 2.15, w: 0.8, h: 0.8,
    fill: { color: i === 5 ? C.accent2 : C.accent1 }, line: { color: i === 5 ? C.accent2 : C.accent1 } });
  s.addText(String(i + 1), { x: x + 0.55, y: 2.15, w: 0.8, h: 0.8, fontSize: 22, bold: true,
    color: C.background1, align: "center", valign: "middle", margin: 0, isTextBox: true });
  if (i < 5) s.addShape(pres.shapes.LINE, { x: x + 1.45, y: 2.55, w: 1.0, h: 0,
    line: { color: HEX.line, width: 2, endArrowType: "triangle" } });
  s.addText(h, { x, y: 3.15, w: 1.9, h: 0.45, fontSize: 17, bold: true, color: C.text1,
    align: "center", margin: 0, isTextBox: true });
  s.addText(b, { x, y: 3.6, w: 1.9, h: 0.8, fontSize: 13, color: C.text1, align: "center",
    valign: "top", margin: 0, isTextBox: true });
  s.addText(t, { x, y: 4.4, w: 1.9, h: 0.4, fontSize: 11, color: C.text2, italic: true,
    align: "center", margin: 0, isTextBox: true });
});
card(s, 0.6, 5.2, 5.95, 1.45, "Three questions from the brief",
  "What drives a rating?  Who travels with whom?  What should each traveller see next?", C.accent1);
card(s, 6.78, 5.2, 5.95, 1.45, "One source of truth",
  "Insights live in the SQL file and flow into the app, the PDF and this deck.", C.accent2);
s.addNotes("Walk through the pipeline left to right. Stress reproducibility: one command rebuilds everything. Each SQL query carries its own What / Why / Action annotation, which the app and the report read directly.");

// ================================================================== 4. DATA QUALITY
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Introduction" });
addTitle(s, "Two data fixes changed the story");
lede(s, "Without them, every destination-level insight would have been wrong.");
card(s, 0.6, 1.95, 6.0, 2.55, "Attractions 'located' in Cameroon",
  "Item.AttractionCityId used local codes 1/2/3, but in City.xlsx CityId 1 is Douala, Cameroon. The addresses prove Bali, Malang and Yogyakarta, so we remapped them to the real Indonesian CityIds.", C.accent4);
card(s, 6.75, 1.95, 6.0, 2.55, "1,668 phantom attractions",
  "Updated_Item.xlsx adds generic rows ('Ancient Temple', 'Main Street, -, -', text type ids) that never appear in a transaction. We excluded them and kept the real 30-attraction catalogue.", C.accent4);
const dq = [["20 users", "continent contradicted country; rebuilt from the Country hierarchy"],
  ["6,048 users", "city sits in a different country; flagged, analysis at country level"],
  ["5,142 visits", "same user, attraction and month; kept as genuine repeats and flagged"],
  ["4 + 1 rows", "missing user city / city name; set to Unknown"]];
dq.forEach(([n, t], i) => {
  const x = 0.6 + (i % 2) * 6.15, y = 4.8 + Math.floor(i / 2) * 0.85;
  s.addText(n, { x, y, w: 1.6, h: 0.6, fontSize: 18, bold: true, color: C.accent1, margin: 0, valign: "middle", isTextBox: true });
  s.addText(t, { x: x + 1.65, y, w: 4.3, h: 0.6, fontSize: 13, color: C.text1, margin: 0, valign: "middle", isTextBox: true });
});
s.addNotes("These were found by profiling, not assumed. The full log of 15 checks is in the app's Data quality page and the PDF report. The SQL assertions in 02_data_cleaning.sql all return zero after cleaning.");

// ================================================================== 5. SOURCE MARKETS
pres.addSection({ title: "Who visits" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Who visits" });
addTitle(s, "Australia anchors demand; Europe is the toughest critic");
const cont = R.continent_mix.Continent.map((c, i) => ({ c, v: R.continent_mix.visit_share_pct[i], r: R.continent_mix.avg_rating[i] }))
  .filter((d) => d.c !== "Unknown");
s.addChart(pres.charts.BAR, [{ name: "Share of visits", labels: cont.map((d) => d.c), values: cont.map((d) => d.v) }],
  chartBase({ x: 0.6, y: 1.35, w: 6.3, h: 3.4, barDir: "bar", chartColors: [HEX.lagoon], showValue: true,
    dataLabelFormatCode: '0.0"%"', dataLabelPosition: "outEnd", catAxisOrientation: "maxMin",
    valAxisHidden: true, valGridLine: { style: "none" }, showTitle: true, title: "Share of visits by traveller continent (%)" }));
const top = R.top_countries;
s.addChart(pres.charts.BAR, [{ name: "Avg rating", labels: top.Country.slice(0, 8), values: top.avg_rating.slice(0, 8) }],
  chartBase({ x: 7.1, y: 1.35, w: 5.6, h: 3.4, barDir: "bar", chartColors: [HEX.marigold], showValue: true,
    dataLabelFormatCode: "0.00", dataLabelPosition: "outEnd", catAxisOrientation: "maxMin", valAxisMinVal: 3.8,
    valAxisMaxVal: 4.35, valAxisHidden: true, valGridLine: { style: "none" }, showTitle: true,
    title: "Average rating, 8 largest markets" }));
wwa(s, 0.6, 4.95, 12.1,
  "Australia supplies 25% of visits at 4.22. Europe gives 25% but rates lowest (4.10). Domestic travellers are the happiest (4.27).",
  "Australians are short-haul repeat visitors who know Bali; Europeans fly long-haul with high expectations that crowded sites miss.",
  "Loyalty and family offers for Australia; premium low-crowd couples itineraries for Europe; grow domestic demand as a hedge.");
s.addNotes("Concentration risk: one country is a quarter of demand. The Netherlands (3.91) and Poland (3.97) are the least satisfied large markets.");

// ================================================================== 6. TRAVEL PARTY
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Who visits" });
addTitle(s, "Every continent travels differently");
lede(s, "Couples dominate overall (41%), but the mix by market should shape the offer.");
const mc = R.mode_by_continent;
const modes = [["Couples", "couples_pct", HEX.lagoon], ["Family", "family_pct", HEX.marigold],
  ["Friends", "friends_pct", HEX.terrace], ["Solo", "solo_pct", HEX.steel], ["Business", "business_pct", HEX.lava]];
s.addChart(pres.charts.BAR, modes.map(([n, key]) => ({ name: n, labels: mc.Continent, values: mc[key] })),
  chartBase({ x: 0.6, y: 1.75, w: 7.6, h: 4.9, barDir: "bar", barGrouping: "percentStacked",
    chartColors: modes.map((m) => m[2]), showValue: true, dataLabelPosition: "ctr", dataLabelColor: "FFFFFF",
    dataLabelFormatCode: '0"%"', showLegend: true, legendPos: "b", catAxisOrientation: "maxMin",
    valAxisHidden: true, valGridLine: { style: "none" } }));
card(s, 8.5, 1.75, 4.2, 1.5, "Europe: couples (51%)", "Long-haul honeymoons and couples' trips.", HEX.lagoon);
card(s, 8.5, 3.4, 4.2, 1.5, "Oceania: families (39%)", "The only continent where family beats couples.", HEX.marigold);
card(s, 8.5, 5.05, 4.2, 1.6, "America: most solo (13%)", "Independent travellers, the least satisfied party (4.09).", HEX.steel);
s.addNotes("Business travellers are tiny (1.2%) but the most satisfied (4.31). Solo travellers are the least satisfied: they bear the full cost and logistics alone and are exposed to touts. Opportunity: small-group solo tours.");

// ================================================================== 7. QUADRANT
pres.addSection({ title: "What they experience" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "What they experience" });
addTitle(s, "Where each attraction stands");
s.addImage({ path: IMG("reports/_charts/quad.png"), x: 0.6, y: 1.3, w: 7.6, h: 4.9 * 7.6 / 8.75,
  altText: "Scatter of visits versus average rating for the 30 attractions" });
card(s, 8.5, 1.35, 4.2, 1.6, "Stars: protect", "Monkey Forest (25% of visits) and Waterbom carry the portfolio.", HEX.lagoon);
card(s, 8.5, 3.1, 4.2, 1.6, "Hidden gems: promote", "Mt Semeru 4.70, Bromo 4.61, Jomblang Cave 4.50, all under 1% of visits.", HEX.terrace);
card(s, 8.5, 4.85, 4.2, 1.8, "Fix first", "Kuta Beach (3.42) and Yogyakarta Palace (3.54): high traffic, low joy.", HEX.lava);
s.addNotes("Read the chart by quadrant. Top right are stars to protect; top left are hidden gems to promote; bottom right needs fixing before any more marketing.");

// ================================================================== 8. WATERBOM vs KUTA
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "What they experience" });
addTitle(s, "Managed beats unmanaged, every single year");
stat(s, 0.6, 1.5, 2.8, "4.65★", "Waterbom Bali", C.accent1, "1.3% detractors\n6,429 visits");
stat(s, 3.5, 1.5, 2.8, "3.42★", "Kuta Beach", C.accent4, "23.1% detractors\n2,765 visits");
const kw = R.kuta_vs_waterbom, yrs = [2015, 2016, 2017, 2018, 2019];
const ser = (name) => yrs.map((y) => kw.avg_rating[kw.VisitYear.findIndex((v, i) => Number(v) === y && kw.Attraction[i] === name)]);
s.addChart(pres.charts.LINE, [{ name: "Waterbom Bali", labels: yrs.map(String), values: ser("Waterbom Bali") },
  { name: "Kuta Beach", labels: yrs.map(String), values: ser("Kuta Beach - Bali") }],
  chartBase({ x: 6.6, y: 1.35, w: 6.1, h: 3.3, chartColors: [HEX.lagoon, HEX.lava], lineSize: 3, lineDataSymbolSize: 9,
    showValue: true, dataLabelFormatCode: "0.00", dataLabelPosition: "t", valAxisMinVal: 3, valAxisMaxVal: 5,
    showLegend: true, legendPos: "b", showTitle: true, title: "Average rating by year" }));
wwa(s, 0.6, 4.25, 5.8,
  "Same island, opposite results, and the gap is stable over time.",
  "Waterbom controls capacity, lifeguards and cleaning; Kuta is a free public beach with crowds, hawkers and plastic wash-ups.",
  "Clean-up and crowd plan for Kuta; steer beach-seekers to Nusa Dua (4.28, 3.8% detractors).");
card(s, 6.6, 4.95, 6.1, 1.7, "The lesson", "Operational control beats location. Apply Waterbom's playbook (capacity limits, standards, staff) to public sites.", HEX.marigold);
s.addNotes("This is the single most actionable contrast in the data. The difference is not the visitors (every party type rates beaches lower), it is how the site is run.");

// ================================================================== 9. CATEGORIES
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "What they experience" });
addTitle(s, "Beaches are high-traffic and low-satisfaction");
const ty = R.attraction_type_performance;
const tyRows = ty.AttractionType.map((t, i) => ({ t, r: ty.avg_rating[i], v: ty.visits[i] }))
  .filter((d) => d.v >= 300).sort((a, b) => b.r - a.r);
s.addChart(pres.charts.BAR, [{ name: "Avg rating", labels: tyRows.map((d) => d.t), values: tyRows.map((d) => d.r) }],
  chartBase({ x: 0.6, y: 1.35, w: 7.4, h: 5.3, barDir: "bar", chartColors: [HEX.lagoon], showValue: true,
    dataLabelFormatCode: "0.00", dataLabelPosition: "outEnd", catAxisOrientation: "maxMin", valAxisMinVal: 3.2,
    valAxisMaxVal: 4.8, valAxisHidden: true, valGridLine: { style: "none" }, showTitle: true,
    title: "Average rating by category (300+ visits)" }));
wwa(s, 8.3, 1.5, 4.4,
  "Beaches: 10,917 visits at 3.85. Water parks top the list at 4.65; historic sites are last at 3.54.",
  "Top categories are managed or guided. Yogyakarta Palace disappoints visitors who arrive without context.",
  "Beach-club partnerships for managed zones; guided storytelling at heritage sites.");
s.addNotes("Category is a strong predictor of satisfaction. Note the overall average is 4.16: beaches, waterfalls, markets and historic sites sit below it.");

// ================================================================== 10. MALANG
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "What they experience" });
addTitle(s, "Malang: the uncrowded Indonesia nobody is selling");
const cp = R.city_performance;
cp.city.forEach((c, i) => {
  const x = 0.6 + i * 4.1;
  const col = c === "Malang" ? C.accent3 : c === "Bali" ? C.accent1 : C.accent2;
  stat(s, x, 1.5, 3.8, `${Number(cp.avg_rating[i]).toFixed(2)}★`, c, col,
    `${pct(cp.share_pct[i])} of visits (${Number(cp.visits[i]).toLocaleString("en-US")})`);
});
card(s, 0.6, 3.75, 6.0, 2.9, "Why so few visitors?",
  "Malang needs a domestic flight or a long drive from Bali and gets little international marketing. The low crowds are part of why the few who go love it: Mt Semeru 4.70, Bromo 4.61.", HEX.terrace);
card(s, 6.75, 3.75, 6.0, 2.9, "The move",
  "Package a 3-day 'Bali + Bromo' extension for Western couples and friend groups. Asian travellers already rank Semeru and Bromo as their two favourite attractions.", HEX.marigold);
s.addNotes("Redistributing even a few percent of Bali demand to Malang relieves Bali's crowding and raises average satisfaction.");

// ================================================================== 11. SEASONALITY
pres.addSection({ title: "When and how" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "When and how" });
addTitle(s, "September and October are the golden window");
const mo = R.monthly_seasonality, mn = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
s.addChart(pres.charts.BAR, [{ name: "Visits", labels: mn, values: mo.visits }],
  chartBase({ x: 0.6, y: 1.35, w: 6.0, h: 3.3, barDir: "col", chartColors: [HEX.marigold], showValue: true,
    dataLabelFontSize: 9, dataLabelPosition: "outEnd", valAxisHidden: true, valGridLine: { style: "none" },
    showTitle: true, title: "Visits by month" }));
s.addChart(pres.charts.LINE, [{ name: "Avg rating", labels: mn, values: mo.avg_rating }],
  chartBase({ x: 6.75, y: 1.35, w: 5.95, h: 3.3, chartColors: [HEX.lagoon], lineSize: 3, lineDataSymbolSize: 8,
    valAxisMinVal: 4.0, valAxisMaxVal: 4.3, valAxisLabelFormatCode: "0.00", showTitle: true,
    title: "Average rating by month" }));
wwa(s, 0.6, 4.9, 12.1,
  "August is busiest (5,026 visits); September-October rate best (4.22-4.23); December rates worst (4.07).",
  "Sep-Oct is still dry but past the European summer peak. December brings monsoon rain plus holiday crowds and peak prices.",
  "Shoulder-season pricing for Sep-Oct; in December promote weather-proof attractions (museums, spas, ballet).");
s.addNotes("The dry season (April-October) carries 62% of visits and rates 4.18 vs 4.12 in the wet season. Most attractions are outdoors, so rain directly hurts the experience.");

// ================================================================== 12. TREND
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "When and how" });
addTitle(s, "Ratings dipped when crowds peaked");
const yt = R.yearly_trend;
s.addChart(pres.charts.BAR, [{ name: "Visits", labels: yt.VisitYear.map(String), values: yt.visits }],
  chartBase({ x: 0.6, y: 1.35, w: 7.4, h: 5.3, barDir: "col", chartColors: [HEX.lagoon], showValue: true,
    dataLabelPosition: "outEnd", dataLabelFormatCode: "#,##0", valAxisHidden: true, valGridLine: { style: "none" },
    showTitle: true, title: "Visits per year" }));
const ev = [["+330%", "2013 to 2016 growth", "Bali's boom years", C.accent1],
  ["4.07★", "lowest rating, 2017-18", "the busiest years: over-tourism", C.accent4],
  ["−26%", "2017", "Mt Agung eruption closed Bali airport", C.accent4],
  ["−91%", "2020", "COVID-19 closed borders to 2022", C.accent4]];
ev.forEach(([n, l, why, col], i) => {
  const y = 1.45 + i * 1.3;
  s.addText(n, { x: 8.3, y, w: 1.75, h: 0.6, fontSize: 28, bold: true, color: col, margin: 0, valign: "middle", isTextBox: true });
  s.addText(l, { x: 10.1, y, w: 2.6, h: 0.35, fontSize: 13, bold: true, color: C.text1, margin: 0, isTextBox: true });
  s.addText(why, { x: 10.1, y: y + 0.35, w: 2.6, h: 0.6, fontSize: 12, color: C.text2, margin: 0, valign: "top", isTextBox: true });
});
s.addNotes("The 2018 decline also coincides with the Lombok earthquakes. Ratings in 2020-2022 look high but rest on fewer than 820 visits in total, so treat them with care. Lesson: growth plans need capacity management, and a crisis playbook should pivot to domestic demand.");

// ================================================================== 13. BEHAVIOUR
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "When and how" });
addTitle(s, "Three in four travellers stop after one attraction");
stat(s, 0.6, 1.5, 3.6, "76%", "review a single attraction", C.accent4, "Only 7% review three or more");
stat(s, 0.6, 3.6, 3.6, "5.6%", "loyal travellers (4+ visits)", C.accent1, "...who generate 19.5% of all visits");
const us = R.user_segments;
s.addChart(pres.charts.BAR, [
  { name: "% of travellers", labels: us.segment.map((x) => x.split(". ")[1]), values: us.pct_travellers },
  { name: "% of visits", labels: us.segment.map((x) => x.split(". ")[1]), values: us.pct_visits }],
  chartBase({ x: 4.6, y: 1.35, w: 8.1, h: 3.6, barDir: "col", barGrouping: "clustered", chartColors: ["9FD3CC", HEX.lagoon],
    showValue: true, dataLabelFormatCode: '0.0"%"', dataLabelPosition: "outEnd", showLegend: true, legendPos: "b",
    valAxisHidden: true, valGridLine: { style: "none" }, showTitle: true, title: "Share of travellers vs share of visits" }));
card(s, 4.6, 5.15, 8.1, 1.5, "Why it matters", "Trips are short and anchored on one icon, and nothing suggests the next stop. Cross-selling is the largest growth lever in the data.", HEX.marigold);
s.addNotes("A loyalty scheme for the top 5.6% protects a fifth of volume. Converting just 10% of one-time travellers into repeat visitors adds at least 2,300 visits.");

// ================================================================== 14. UBUD LOOP
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "When and how" });
addTitle(s, "The Ubud Nature Loop already sells itself");
lede(s, "Travellers who reviewed both attractions (market-basket analysis in SQL)");
const nodes = [["Sacred Monkey\nForest", 3.0, 2.2, HEX.lagoon], ["Tegalalang\nRice Terrace", 0.9, 4.6, HEX.terrace], ["Tegenungan\nWaterfall", 5.1, 4.6, HEX.marigold]];
s.addShape(pres.shapes.LINE, { x: 2.3, y: 3.6, w: 1.2, h: 1.3, flipH: true, line: { color: HEX.line, width: 6 } });
s.addShape(pres.shapes.LINE, { x: 4.3, y: 3.6, w: 1.2, h: 1.3, line: { color: HEX.line, width: 4 } });
s.addShape(pres.shapes.LINE, { x: 2.6, y: 5.4, w: 2.5, h: 0, line: { color: HEX.line, width: 3 } });
nodes.forEach(([n, x, y, col]) => {
  s.addShape(pres.shapes.OVAL, { x, y, w: 1.7, h: 1.7, fill: { color: col }, line: { color: col } });
  s.addText(n, { x, y, w: 1.7, h: 1.7, fontSize: 12, bold: true, color: "FFFFFF", align: "center", valign: "middle", margin: 0, isTextBox: true });
});
s.addText("2,210", { x: 1.15, y: 3.55, w: 1.2, h: 0.4, fontSize: 16, bold: true, color: C.text1, margin: 0, align: "right", isTextBox: true });
s.addText("892", { x: 5.4, y: 3.55, w: 1.0, h: 0.4, fontSize: 16, bold: true, color: C.text1, margin: 0, isTextBox: true });
s.addText("710", { x: 3.3, y: 5.5, w: 1.2, h: 0.4, fontSize: 16, bold: true, color: C.text1, margin: 0, align: "center", isTextBox: true });
const pairs = R.co_visit_pairs;
s.addTable([[{ text: "Top co-visited pairs", options: { bold: true, color: HEX.ink, fill: { color: HEX.mist } } },
  { text: "Travellers", options: { bold: true, color: HEX.ink, fill: { color: HEX.mist }, align: "right" } }],
  ...pairs.attraction_a.slice(0, 6).map((a, i) => [
    { text: `${a.replace(" Sanctuary", "")} + ${pairs.attraction_b[i]}`, options: { color: HEX.ink } },
    { text: Number(pairs.shared_travellers[i]).toLocaleString("en-US"), options: { color: HEX.ink, align: "right" } }])],
  { x: 7.4, y: 1.8, w: 5.3, colW: [4.1, 1.2], fontSize: 12, fontFace: "Calibri",
    border: { type: "solid", pt: 0.5, color: HEX.line }, rowH: 0.42 });
card(s, 7.4, 5.0, 5.3, 1.65, "Action", "All three sit within about 20 minutes of Ubud. Sell one bundle ticket with transport, promoted at Monkey Forest's exit.", HEX.marigold);
s.addNotes("This is the recommender's logic made visible. The query uses a self-join on distinct user-attraction pairs.");

// ================================================================== 15. MODELS
pres.addSection({ title: "Prediction and product" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Prediction and product" });
addTitle(s, "Every model beats its baseline, honestly measured");
const r = M.regression, c = M.classification, rc = M.recommender;
s.addChart(pres.charts.BAR, [
  { name: "Naive baseline", labels: ["Rating MAE (lower is better)", "Travel-party macro-F1", "Recommender HitRate@3"],
    values: [r.Baseline_MAE, c.Baseline_Macro_F1, rc["Popularity_HitRate@3"]] },
  { name: "Our model", labels: ["Rating MAE (lower is better)", "Travel-party macro-F1", "Recommender HitRate@3"],
    values: [r.MAE, c.Macro_F1, rc["HitRate@3"]] }],
  chartBase({ x: 0.6, y: 1.35, w: 7.2, h: 5.3, barDir: "col", barGrouping: "clustered", chartColors: ["C9D6D5", HEX.lagoon],
    showValue: true, dataLabelFormatCode: "0.000", dataLabelPosition: "outEnd", showLegend: true, legendPos: "b",
    valAxisMaxVal: 1, valAxisHidden: true, valGridLine: { style: "none" } }));
card(s, 8.1, 1.35, 4.6, 1.6, "Rating: 7% lower error", `MAE ${r.MAE.toFixed(2)} vs ${r.Baseline_MAE.toFixed(2)}. Ranks at-risk market-attraction pairs.`, HEX.lagoon);
card(s, 8.1, 3.1, 4.6, 1.6, "Party: 63% top-2 hit", `Macro-F1 ${c.Macro_F1.toFixed(2)} vs ${c.Baseline_Macro_F1.toFixed(2)}. Orders family vs couples offers.`, HEX.marigold);
card(s, 8.1, 4.85, 4.6, 1.8, "Recommender: +17% lift", `HitRate@3 ${(100 * rc["HitRate@3"]).toFixed(1)}% vs ${(100 * rc["Popularity_HitRate@3"]).toFixed(1)}% for 'most popular'.`, HEX.terrace);
s.addNotes("Why modest scores are the honest answer: ratings depend on weather, crowds and mood, none of which are in the data. We refused leakage: averages are learned on the training split only. Plain accuracy would reward always guessing 'Couples'. Improvement path: capture party type and trip length at booking, and add weather and crowd feeds.");

// ================================================================== 16. APP
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Prediction and product" });
addTitle(s, "An interactive app with a live SQL playground");
s.addImage({ path: IMG("presentation/_img/app_overview.png"), x: 0.6, y: 1.35, w: 6.0, h: 6.0 * 860 / 1440,
  altText: "Streamlit overview dashboard", shadow: shadow() });
s.addImage({ path: IMG("presentation/_img/app_sql.png"), x: 6.75, y: 1.35, w: 6.0, h: 6.0 * 860 / 1440,
  altText: "Streamlit SQL playground", shadow: shadow() });
const feats = [["10 pages", "dashboards, SQL, ML, data quality"], ["Live filters", "year, continent, party, city, type"],
  ["SQL playground", "read-only, blocks writes, charts any result"], ["Predict + recommend", "real-time model scoring"]];
feats.forEach(([h, b], i) => {
  const x = 0.6 + i * 3.07;
  s.addShape(pres.shapes.OVAL, { x, y: 5.3, w: 0.26, h: 0.26, fill: { color: C.accent2 }, line: { color: C.accent2 } });
  s.addText(h, { x: x + 0.38, y: 5.22, w: 2.6, h: 0.42, fontSize: 14, bold: true, color: C.text1, margin: 0, isTextBox: true });
  s.addText(b, { x: x + 0.38, y: 5.64, w: 2.6, h: 0.8, fontSize: 12, color: C.text2, margin: 0, valign: "top", isTextBox: true });
});
s.addNotes("Demo order: Overview, apply a filter (e.g. Europe), the attraction quadrant, the SQL insights library, then write a query live in the playground. Finish with a recommendation for a new traveller profile.");

// ================================================================== 17. ACTION PLAN
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Prediction and product" });
addTitle(s, "Action plan, ranked by impact and effort");
const plan = [["Next-attraction recommendations at booking and exits", "76% one-stop; +17% model lift", "High", "Low"],
  ["Ubud Nature Loop bundle ticket", "2,210 already combine the top pair", "High", "Low"],
  ["Kuta clean-up and crowd plan; steer to Nusa Dua", "23% vs 3.8% detractors", "High", "Med"],
  ["Guided storytelling at heritage sites", "Historic sites rate 3.54", "Med", "Low"],
  ["'Bali + Bromo' extension package", "Malang 4.37; Bromo 4.61", "Med", "Med"],
  ["Sep-Oct pricing; December rain plans", "Best 4.23 vs worst 4.07", "Med", "Low"],
  ["Domestic family packages; SG/MY deep-dive", "Domestic 4.27; SG/MY 4.03", "Med", "Med"]];
const hdr = (t, al = "left") => ({ text: t, options: { bold: true, color: "FFFFFF", fill: { color: HEX.ink }, align: al } });
const lvl = (t) => ({ text: t, options: { bold: true, align: "center", color: t === "High" ? HEX.lagoon : t === "Low" ? HEX.lagoon : "9A6A16" } });
s.addTable([[hdr("Action"), hdr("Evidence"), hdr("Impact", "center"), hdr("Effort", "center")],
  ...plan.map(([a, e, i, f], n) => [
    { text: a, options: { color: HEX.ink, fill: { color: n % 2 ? "FFFFFF" : HEX.mist } } },
    { text: e, options: { color: HEX.slate, fill: { color: n % 2 ? "FFFFFF" : HEX.mist } } },
    Object.assign(lvl(i), { options: Object.assign(lvl(i).options, { fill: { color: n % 2 ? "FFFFFF" : HEX.mist } }) }),
    Object.assign(lvl(f), { options: Object.assign(lvl(f).options, { fill: { color: n % 2 ? "FFFFFF" : HEX.mist } }) })])],
  { x: 0.6, y: 1.4, w: 12.1, colW: [5.6, 4.1, 1.2, 1.2], fontSize: 13, fontFace: "Calibri", rowH: 0.62,
    border: { type: "solid", pt: 0.5, color: HEX.line }, valign: "middle" });
s.addNotes("Start with the top two: both are high impact and low effort, and both are powered by work already built (the recommender and the co-visit SQL).");

// ================================================================== 18. CLOSING
s = pres.addSlide({ masterName: "CLOSING_DARK", sectionTitle: "Prediction and product" });
s.addText("Three moves for next quarter", { placeholder: "title" });
[["Spread demand", "Recommendations and bundles move travellers from crowded icons to high-rated gems.", HEX.lagoon],
 ["Fix the hot-spots", "Kuta Beach and Yogyakarta Palace first, using Waterbom's operating model.", HEX.lava],
 ["Hedge the mix", "Grow domestic and shoulder-season demand before the next shock.", HEX.marigold]]
  .forEach(([h, b, col], i) => {
    const x = 0.8 + i * 4.0;
    s.addShape(pres.shapes.OVAL, { x, y: 2.2, w: 0.9, h: 0.9, fill: { color: col }, line: { color: col } });
    s.addText(h, { x, y: 3.35, w: 3.6, h: 0.6, fontSize: 22, bold: true, color: "FFFFFF", margin: 0, isTextBox: true });
    s.addText(b, { x, y: 4.0, w: 3.5, h: 1.3, fontSize: 15, color: "CFE7E4", margin: 0, valign: "top", isTextBox: true });
  });
s.addImage({ path: IMG("assets/logo_full_dark.png"), x: 0.8, y: 6.1, w: 3.0, h: 0.79 });
s.addText("Deliverables: SQL scripts, Streamlit app, Power BI pack, insights report, this deck",
  { x: 4.2, y: 6.3, w: 8.4, h: 0.4, fontSize: 12, color: "9FD3CC", margin: 0, align: "right", isTextBox: true });
s.addNotes("Close by restating the three moves and inviting questions. Offer a live demo of the SQL playground if time allows.");

// ------------------------------------------------------------------ write
(async () => {
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("Deck ->", OUT);
})();

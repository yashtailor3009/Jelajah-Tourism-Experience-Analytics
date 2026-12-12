/* ==========================================================================
   03_analysis_queries.sql  —  Business Intelligence query library
   --------------------------------------------------------------------------
   Engine : SQLite 3.25+ (window functions). Portable to MySQL 8 / PostgreSQL.
   Tables : fact_visit + dim_* (see 01_schema.sql) and the helper view vw_visit.

   FORMAT  Every query is preceded by a metadata block that the Streamlit app
           parses to build its "SQL Insights" page:
              -- @id       unique key
              -- @section  business theme
              -- @title    question the query answers
              -- @insight  what the result shows (the "what")
              -- @why      the most likely reason (the "why")
              -- @action   recommended business action (the "so what")
           Keep the format if you add queries and they appear in the app
           automatically.

   SECTIONS
      1. Executive KPIs             5. Seasonality & trends
      2. Customer geography         6. Customer behaviour & segmentation
      3. Attraction performance     7. Advanced analytics (window functions)
      4. Visit mode (travel party)
   ========================================================================== */


/* =========================================================== 1. EXECUTIVE KPIs */

-- @id: kpi_overview
-- @section: 1. Executive KPIs
-- @title: What are the headline numbers of the business?
-- @insight: 52,930 visits by 33,530 travellers to 30 attractions. Average rating is 4.16/5; 79.2% of visits are rated 4-5 and only 6.2% are rated 1-2, giving a net satisfaction score of +73.
-- @why: Indonesia's flagship attractions are strong products; dissatisfaction is concentrated in a few places (see section 3) rather than spread across the portfolio.
-- @action: Track Net Satisfaction (% 4-5 minus % 1-2) as the north-star KPI and fix the few detractor hot-spots instead of broad campaigns.
SELECT  COUNT(*)                                              AS total_visits,
        COUNT(DISTINCT UserId)                                AS unique_travellers,
        COUNT(DISTINCT AttractionId)                          AS attractions,
        ROUND(AVG(Rating), 3)                                 AS avg_rating,
        ROUND(100.0 * SUM(Rating >= 4) / COUNT(*), 1)         AS pct_promoters,
        ROUND(100.0 * SUM(Rating <= 2) / COUNT(*), 1)         AS pct_detractors,
        ROUND(100.0 * SUM(Rating >= 4) / COUNT(*)
            - 100.0 * SUM(Rating <= 2) / COUNT(*), 1)         AS net_satisfaction,
        ROUND(1.0 * COUNT(*) / COUNT(DISTINCT UserId), 2)     AS visits_per_traveller
FROM fact_visit;

-- @id: rating_distribution
-- @section: 1. Executive KPIs
-- @title: How are ratings distributed?
-- @insight: 45% of all visits earn a perfect 5 and 34% a 4. The distribution is heavily left-skewed: a 3 is effectively a disappointment in this market.
-- @why: Review platforms show strong positivity bias; travellers who had a mediocre experience often rate 3 rather than 1-2, so a 3 should be read as a warning sign.
-- @action: Treat ratings of 3 or below as "at-risk" in service-recovery workflows, not only 1-2.
SELECT  Rating,
        COUNT(*)                                                  AS visits,
        ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)        AS pct_of_visits
FROM fact_visit
GROUP BY Rating
ORDER BY Rating DESC;


/* ====================================================== 2. CUSTOMER GEOGRAPHY */

-- @id: continent_mix
-- @section: 2. Customer geography
-- @title: Which continents do our travellers come from, and how happy are they?
-- @insight: Asia (29.6%), Australia & Oceania (28.1%) and Europe (25.1%) supply 83% of visits. Oceania is both large AND the happiest (4.21); Europe is the least satisfied major market (4.10).
-- @why: Australians are short-haul repeat visitors who know Bali well and pick experiences that suit them; European visitors fly long-haul with higher expectations, and the gap between expectation and crowded reality shows up in ratings.
-- @action: Protect Oceania with loyalty offers; for Europe, sell curated, less-crowded itineraries (early entry, guided cultural tours) that match long-haul expectations.
SELECT  Continent,
        COUNT(*)                                                  AS visits,
        COUNT(DISTINCT UserId)                                    AS travellers,
        ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)        AS visit_share_pct,
        ROUND(AVG(Rating), 3)                                     AS avg_rating
FROM vw_visit
GROUP BY Continent
ORDER BY visits DESC;

-- @id: top_countries
-- @section: 2. Customer geography
-- @title: Which source countries matter most?
-- @insight: Australia alone is 25.2% of all visits, more than the UK and US combined. Domestic Indonesian travellers are only 9% of visits yet give the highest rating of the top 10 (4.27). Singapore and Malaysia rate lowest (4.03).
-- @why: Australia has direct cheap flights to Bali. Domestic visitors know what to expect and travel off the international peak. Singapore and Malaysia visitors are frequent, short-break regional travellers who compare Bali against many recent trips and are price-sensitive.
-- @action: Do not over-rely on one market (Australia = concentration risk). Grow domestic tourism, which is happier and less exposed to border closures.
SELECT  Country,
        COUNT(*)                                                  AS visits,
        ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)        AS share_pct,
        ROUND(AVG(Rating), 3)                                     AS avg_rating
FROM vw_visit
GROUP BY Country
ORDER BY visits DESC
LIMIT 15;

-- @id: domestic_vs_international
-- @section: 2. Customer geography
-- @title: Domestic vs international travellers
-- @insight: Domestic travellers rate 4.27 vs 4.15 for international, and 34% travel as families (vs 28%).
-- @why: Locals visit with family during school holidays, know the culture, and are less affected by language or pricing surprises.
-- @action: Build family-bundle pricing for domestic tourists, a resilient segment that kept travelling when borders closed.
SELECT  CASE WHEN Country = 'Indonesia' THEN 'Domestic' ELSE 'International' END AS segment,
        COUNT(*)                                                  AS visits,
        ROUND(AVG(Rating), 3)                                     AS avg_rating,
        ROUND(100.0 * SUM(VisitMode = 'Family') / COUNT(*), 1)    AS pct_family
FROM vw_visit
GROUP BY segment;


/* ================================================ 3. ATTRACTION PERFORMANCE */

-- @id: attraction_scorecard
-- @section: 3. Attraction performance
-- @title: Attraction scorecard: volume, satisfaction and detractor rate
-- @insight: Sacred Monkey Forest takes 24.9% of all visits. Waterbom Bali is the standout (6,429 visits, 4.65 rating, only 1.3% detractors). Kuta Beach is the problem child: 23.1% of its visitors rate it 1-2.
-- @why: Waterbom is a managed, ticketed experience with controlled capacity and consistent quality. Kuta is a free public beach that suffers from overcrowding, hawkers, litter and seasonal plastic wash-ups, so the experience varies with the day.
-- @action: Use Waterbom's model (capacity control, cleanliness standards) as the benchmark; prioritise Kuta for a clean-up and crowd-management programme.
SELECT  Attraction,
        AttractionType,
        AttractionCityName                                        AS city,
        COUNT(*)                                                  AS visits,
        ROUND(AVG(Rating), 3)                                     AS avg_rating,
        ROUND(100.0 * SUM(Rating <= 2) / COUNT(*), 1)             AS detractor_pct,
        RANK() OVER (ORDER BY COUNT(*) DESC)                      AS volume_rank,
        RANK() OVER (ORDER BY AVG(Rating) DESC)                   AS rating_rank
FROM vw_visit
GROUP BY AttractionId
ORDER BY visits DESC;

-- @id: attraction_type_performance
-- @section: 3. Attraction performance
-- @title: Which attraction categories deliver the best experience?
-- @insight: Beaches are the 2nd-largest category (10,917 visits) but the 2nd-lowest rated (3.85). Water Parks (4.65), Spas (4.57) and Caverns (4.50) top satisfaction. Historic Sites score lowest (3.54).
-- @why: Beaches are uncontrolled public spaces, so quality depends on crowds and cleanliness. Top-rated categories are guided or capacity-limited experiences. Historic Sites (Yogyakarta Palace) disappoint when visitors arrive without context or a guide.
-- @action: Add guided storytelling to heritage sites; position beaches with "best time to visit" guidance and partner with beach-club operators for managed zones.
SELECT  AttractionType,
        COUNT(DISTINCT AttractionId)                              AS attractions,
        COUNT(*)                                                  AS visits,
        ROUND(AVG(Rating), 3)                                     AS avg_rating,
        ROUND(100.0 * SUM(Rating <= 2) / COUNT(*), 1)             AS detractor_pct
FROM vw_visit
GROUP BY AttractionType
ORDER BY visits DESC;

-- @id: city_performance
-- @section: 3. Attraction performance
-- @title: Bali vs Malang vs Yogyakarta
-- @insight: Bali captures 85.3% of visits. Malang has only 1.6% of visits but the HIGHEST rating (4.37). Yogyakarta trails on satisfaction (3.99).
-- @why: Bali has the international airport and brand recognition. Malang is a hidden gem: low crowds and nature/volcano experiences (Bromo 4.61, Semeru 4.70) delight the few who go. Yogyakarta's heritage sites need interpretation that visitors often don't get.
-- @action: Market Malang as "the uncrowded Indonesia" to spread demand away from saturated Bali; invest in guiding for Yogyakarta.
SELECT  AttractionCityName                                        AS city,
        COUNT(DISTINCT AttractionId)                              AS attractions,
        COUNT(*)                                                  AS visits,
        ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)        AS share_pct,
        ROUND(AVG(Rating), 3)                                     AS avg_rating
FROM vw_visit
GROUP BY AttractionCityName
ORDER BY visits DESC;

-- @id: hidden_gems
-- @section: 3. Attraction performance
-- @title: Hidden gems: highly rated but rarely visited
-- @insight: Mount Semeru (4.70), Bromo Tengger Semeru NP (4.61), Spa Khayangan (4.57) and Jomblang Cave (4.50) all rate above Waterbom-level satisfaction but each gets less than 1% of visits.
-- @why: These are outside Bali, need a domestic flight or long drive, and receive little marketing, not because the experience is weak.
-- @action: Feature them in recommendations and package "Bali + Bromo" extensions; small marketing spend, high satisfaction payoff.
SELECT  Attraction, AttractionCityName AS city, AttractionType,
        COUNT(*)                     AS visits,
        ROUND(AVG(Rating), 3)        AS avg_rating
FROM vw_visit
GROUP BY AttractionId
HAVING AVG(Rating) >= 4.3 AND COUNT(*) < 1000
ORDER BY avg_rating DESC;


/* ====================================================== 4. VISIT MODE */

-- @id: visit_mode_mix
-- @section: 4. Visit mode (travel party)
-- @title: Who travels with whom?
-- @insight: Couples dominate (40.8%), then Family (28.7%) and Friends (20.7%). Business is tiny (1.2%) but the most satisfied (4.31); Solo is the least satisfied (4.09).
-- @why: Bali is a honeymoon and romance destination. Business visitors fit in short, curated outings, often hosted. Solo travellers carry the full cost and logistics alone and are more exposed to touts and scams.
-- @action: Couples packages are the core product; create safe, social "solo traveller" group tours to lift the weakest segment.
SELECT  VisitMode,
        COUNT(*)                                                  AS visits,
        ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)        AS share_pct,
        ROUND(AVG(Rating), 3)                                     AS avg_rating
FROM vw_visit
GROUP BY VisitMode
ORDER BY visits DESC;

-- @id: mode_by_continent
-- @section: 4. Visit mode (travel party)
-- @title: Travel party mix by continent (percentage of each continent's visits)
-- @insight: Europeans travel as Couples (51%); Oceania is the only continent where Family beats Couples (39% vs 37%); Americans have the highest Solo share (13%); Asia has the most Business travel (2.4%).
-- @why: School-holiday family trips from Australia are short and cheap; Europeans come on long-haul honeymoons and couples' holidays; North American travellers include more independent backpackers.
-- @action: Localise campaigns: honeymoon creative for Europe, family deals timed to Australian school holidays, solo/adventure content for the US.
SELECT  Continent,
        ROUND(100.0 * SUM(VisitMode = 'Couples')  / COUNT(*), 1) AS couples_pct,
        ROUND(100.0 * SUM(VisitMode = 'Family')   / COUNT(*), 1) AS family_pct,
        ROUND(100.0 * SUM(VisitMode = 'Friends')  / COUNT(*), 1) AS friends_pct,
        ROUND(100.0 * SUM(VisitMode = 'Solo')     / COUNT(*), 1) AS solo_pct,
        ROUND(100.0 * SUM(VisitMode = 'Business') / COUNT(*), 1) AS business_pct,
        COUNT(*)                                                 AS visits
FROM vw_visit
WHERE Continent <> 'Unknown'
GROUP BY Continent
ORDER BY visits DESC;

-- @id: mode_by_type
-- @section: 4. Visit mode (travel party)
-- @title: Which attraction types attract which travel party?
-- @insight: Water Parks are a family product (61% of Waterbom visits are families). Beaches disappoint every party type (3.79-3.88) except Business. Nature sites are a couples' favourite (6,391 visits at 4.30).
-- @why: Kids drive water-park demand; nature and temple sites suit romantic sightseeing; beach dissatisfaction is about the site, not the visitor.
-- @action: Cross-sell Waterbom in every family package; fix beaches at the source rather than re-targeting audiences.
SELECT  AttractionType, VisitMode,
        COUNT(*)                                                  AS visits,
        ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (PARTITION BY AttractionType), 1)
                                                                  AS pct_within_type,
        ROUND(AVG(Rating), 2)                                     AS avg_rating
FROM vw_visit
GROUP BY AttractionType, VisitMode
HAVING COUNT(*) >= 30
ORDER BY AttractionType, visits DESC;


/* ================================================ 5. SEASONALITY & TRENDS */

-- @id: yearly_trend
-- @section: 5. Seasonality & trends
-- @title: How did visits and satisfaction change over the years?
-- @insight: Visits grew +330% from 2013 to a 2016 peak (12,823), fell 26% in 2017 and kept falling through 2019, then collapsed 91% in 2020. Ratings dipped to 4.07 in 2017-18 while volume was highest.
-- @why: Ratings fell exactly when crowds peaked, a sign of over-tourism. Mount Agung's eruption (Nov 2017, Bali airport closed) and the Lombok earthquakes (2018) hit arrivals; COVID-19 closed Bali to foreigners from 2020 to 2022. The higher 2020-22 ratings come from small, uncrowded samples.
-- @action: Satisfaction is volume-sensitive. Growth plans must include capacity management, and a crisis playbook should pivot to domestic demand.
SELECT  VisitYear,
        COUNT(*)                                                         AS visits,
        ROUND(AVG(Rating), 3)                                            AS avg_rating,
        LAG(COUNT(*)) OVER (ORDER BY VisitYear)                          AS prev_year_visits,
        ROUND(100.0 * (COUNT(*) - LAG(COUNT(*)) OVER (ORDER BY VisitYear))
              / LAG(COUNT(*)) OVER (ORDER BY VisitYear), 1)              AS yoy_growth_pct
FROM fact_visit
GROUP BY VisitYear
ORDER BY VisitYear;

-- @id: monthly_seasonality
-- @section: 5. Seasonality & trends
-- @title: Which months are busiest and which are best rated?
-- @insight: August is the busiest month (5,026 visits) and February the quietest (3,671). September-October combine high volume with the best ratings (4.22-4.23); December has the lowest rating (4.07).
-- @why: The dry season (Apr-Oct) brings sunshine and European summer holidays. September-October is the sweet spot: still dry but past the peak crowds. December combines monsoon rain with Christmas/New Year crowds and peak pricing.
-- @action: Promote September-October as the "golden window"; manage December expectations (rain plans, indoor alternatives, crowd alerts).
SELECT  VisitMonth,
        MAX(Season)                                                AS season,
        COUNT(*)                                                   AS visits,
        ROUND(AVG(Rating), 3)                                      AS avg_rating,
        RANK() OVER (ORDER BY COUNT(*) DESC)                       AS busy_rank
FROM fact_visit
GROUP BY VisitMonth
ORDER BY VisitMonth;

-- @id: season_comparison
-- @section: 5. Seasonality & trends
-- @title: Dry season vs wet season
-- @insight: The dry season carries 61.7% of visits and rates 4.18 vs 4.12 in the wet season.
-- @why: Most attractions are outdoors (beaches, rice terraces, volcanoes, waterfalls), so rain directly degrades the experience.
-- @action: Offer wet-season discounts and promote indoor or weather-proof attractions (museums, spas, ballet) from November to March.
SELECT  Season,
        COUNT(*)                                                   AS visits,
        ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)         AS share_pct,
        ROUND(AVG(Rating), 3)                                      AS avg_rating
FROM fact_visit
GROUP BY Season;

-- @id: kuta_vs_waterbom
-- @section: 5. Seasonality & trends
-- @title: Consistency check: Kuta Beach vs Waterbom Bali over time
-- @insight: Waterbom stays between 4.57 and 4.70 every single year. Kuta peaked at 3.58 in 2016 and fell to 3.23 in 2018.
-- @why: Waterbom's quality is engineered (operations, staffing, capacity), so it does not swing with crowds. Kuta's quality degrades as visitor numbers and pollution grow.
-- @action: Proof that operational control beats location. Push managed-experience upgrades for public sites.
SELECT  VisitYear, Attraction,
        COUNT(*)                     AS visits,
        ROUND(AVG(Rating), 2)        AS avg_rating
FROM vw_visit
WHERE Attraction IN ('Kuta Beach - Bali', 'Waterbom Bali')
  AND VisitYear BETWEEN 2013 AND 2019
GROUP BY VisitYear, Attraction
ORDER BY Attraction, VisitYear;


/* ================================= 6. CUSTOMER BEHAVIOUR & SEGMENTATION */

-- @id: user_segments
-- @section: 6. Customer behaviour & segmentation
-- @title: One-time vs occasional vs loyal travellers
-- @insight: 68% of travellers are one-time visitors, but the 5.6% "loyal" travellers (4+ visits) generate 19.5% of all visits, 3.5x their share.
-- @why: Most travellers review a single highlight. A small core of frequent visitors (often Australians) returns repeatedly.
-- @action: A loyalty programme aimed at the top 5.6% protects one-fifth of volume; converting even 10% of one-timers into repeat visitors adds at least 2,300 visits (one extra visit each).
WITH per_user AS (
    SELECT UserId, COUNT(*) AS n_visits, AVG(Rating) AS avg_rating
    FROM fact_visit
    GROUP BY UserId
)
SELECT  CASE WHEN n_visits = 1 THEN '1. One-time'
             WHEN n_visits <= 3 THEN '2. Occasional (2-3)'
             ELSE '3. Loyal (4+)' END                              AS segment,
        COUNT(*)                                                   AS travellers,
        ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)         AS pct_travellers,
        SUM(n_visits)                                              AS visits,
        ROUND(100.0 * SUM(n_visits) / SUM(SUM(n_visits)) OVER (), 1) AS pct_visits,
        ROUND(AVG(avg_rating), 3)                                  AS avg_rating
FROM per_user
GROUP BY segment
ORDER BY segment;

-- @id: attraction_breadth
-- @section: 6. Customer behaviour & segmentation
-- @title: How many different attractions does a traveller visit?
-- @insight: 76.3% of travellers have reviewed only ONE attraction; just 7.3% reviewed three or more.
-- @why: Itineraries are short and centred on one icon (usually Monkey Forest). There is no joined-up "next stop" suggestion.
-- @action: Biggest growth lever in the data: cross-selling. This is exactly what the recommendation engine in the app is built for.
WITH per_user AS (
    SELECT UserId, COUNT(DISTINCT AttractionId) AS n_attractions
    FROM fact_visit GROUP BY UserId
)
SELECT  n_attractions,
        COUNT(*)                                                   AS travellers,
        ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)         AS pct_travellers,
        ROUND(100.0 * SUM(COUNT(*)) OVER (ORDER BY n_attractions)
              / SUM(COUNT(*)) OVER (), 1)                          AS cumulative_pct
FROM per_user
GROUP BY n_attractions
ORDER BY n_attractions;

-- @id: repeat_visit_effect
-- @section: 6. Customer behaviour & segmentation
-- @title: Do same-month repeat visits rate differently?
-- @insight: Repeat visits in the same month rate 4.04 vs 4.17 for first visits.
-- @why: Novelty wears off; a second visit exposes the crowds and commercial side that first-timers overlook.
-- @action: Give repeat visitors something new (different time slot, behind-the-scenes or guided add-ons).
SELECT  CASE IsRepeatVisit WHEN 1 THEN 'Repeat (same month)' ELSE 'First visit' END AS visit_type,
        COUNT(*)                        AS visits,
        ROUND(AVG(Rating), 3)           AS avg_rating
FROM fact_visit
GROUP BY IsRepeatVisit;


/* ======================= 7. ADVANCED ANALYTICS (window functions, CTEs) */

-- @id: pareto_attractions
-- @section: 7. Advanced analytics
-- @title: Pareto: how concentrated is demand?
-- @insight: The top 3 attractions (10% of the portfolio) capture 48% of visits, and the top 8 capture 77%. The bottom 15 attractions share less than 4%.
-- @why: All of the top 8 are in Bali, close to the main resort areas (Ubud, Kuta, Seminyak).
-- @action: Concentration means fragility (one closure hurts badly) and overcrowding. Use recommendations to redistribute demand to the long tail.
WITH a AS (
    SELECT Attraction, COUNT(*) AS visits
    FROM vw_visit GROUP BY Attraction
)
SELECT  ROW_NUMBER() OVER (ORDER BY visits DESC)                       AS rank_no,
        Attraction,
        visits,
        ROUND(100.0 * SUM(visits) OVER (ORDER BY visits DESC
              ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
              / SUM(visits) OVER (), 1)                                AS cumulative_pct
FROM a
ORDER BY visits DESC;

-- @id: co_visit_pairs
-- @section: 7. Advanced analytics
-- @title: Market basket: which attractions are visited by the same traveller?
-- @insight: Monkey Forest + Tegalalang Rice Terrace is by far the strongest pair (2,210 shared travellers), followed by Monkey Forest + Waterbom and Monkey Forest + Tegenungan Waterfall.
-- @why: Monkey Forest, Tegalalang and Tegenungan are all within about 20 minutes of Ubud, a natural half-day loop.
-- @action: Sell an "Ubud Nature Loop" bundle ticket with transport; place cross-promotion at Monkey Forest's exit.
WITH ua AS (SELECT DISTINCT UserId, Attraction FROM vw_visit)
SELECT  a.Attraction  AS attraction_a,
        b.Attraction  AS attraction_b,
        COUNT(*)      AS shared_travellers
FROM ua a
JOIN ua b ON a.UserId = b.UserId AND a.Attraction < b.Attraction
GROUP BY a.Attraction, b.Attraction
ORDER BY shared_travellers DESC
LIMIT 10;

-- @id: top_attraction_per_continent
-- @section: 7. Advanced analytics
-- @title: Best-rated attraction for each continent (min. 50 visits)
-- @insight: Waterbom Bali is the No.1 rated attraction for Africa, America, Europe and Oceania. Asia is the exception: Mount Semeru (4.75) and Bromo (4.67) beat it, and Asians account for 288 of Bromo's 381 visits.
-- @why: Waterbom is a universally strong managed product. Asian (especially Indonesian and regional) travellers know and can reach East Java's volcano circuit; Western visitors rarely leave Bali.
-- @action: Use Waterbom as the hero product for Western markets; for Western travellers, the Bromo/Semeru experience Asians love is a proven, under-sold upgrade.
WITH ranked AS (
    SELECT  Continent, Attraction,
            COUNT(*)                                                   AS visits,
            ROUND(AVG(Rating), 3)                                      AS avg_rating,
            DENSE_RANK() OVER (PARTITION BY Continent ORDER BY AVG(Rating) DESC) AS rk
    FROM vw_visit
    WHERE Continent <> 'Unknown'
    GROUP BY Continent, Attraction
    HAVING COUNT(*) >= 50
)
SELECT Continent, rk AS rank_in_continent, Attraction, visits, avg_rating
FROM ranked
WHERE rk <= 3
ORDER BY Continent, rk;

-- @id: cohort_first_year
-- @section: 7. Advanced analytics
-- @title: Cohorts: do travellers come back in later years?
-- @insight: 20.5% of the 2013 cohort came back in a later year, falling to 8.2% for 2016 and 2.3% for 2018.
-- @why: Part of the decline is mechanical (later cohorts had fewer years left to return, i.e. right-censoring, and COVID removed 2020-22). The rest is real: Indonesia is a once-every-few-years trip for most long-haul travellers.
-- @action: Retention marketing should target short-haul markets (Australia, Singapore, Malaysia) where repeat trips are realistic.
WITH first_visit AS (
    SELECT UserId, MIN(VisitYear) AS cohort_year FROM fact_visit GROUP BY UserId
),
later AS (
    SELECT DISTINCT f.UserId
    FROM fact_visit f JOIN first_visit fv ON fv.UserId = f.UserId
    WHERE f.VisitYear > fv.cohort_year
)
SELECT  fv.cohort_year,
        COUNT(*)                                                    AS new_travellers,
        SUM(l.UserId IS NOT NULL)                                   AS returned_later,
        ROUND(100.0 * SUM(l.UserId IS NOT NULL) / COUNT(*), 1)      AS return_rate_pct
FROM first_visit fv
LEFT JOIN later l ON l.UserId = fv.UserId
GROUP BY fv.cohort_year
ORDER BY fv.cohort_year;

-- @id: country_satisfaction_gap
-- @section: 7. Advanced analytics
-- @title: Which large markets are under-served? (rating vs global average, min. 500 visits)
-- @insight: Netherlands (-0.25), Poland (-0.18), Singapore (-0.13) and Malaysia (-0.13) rate clearly below average; Indonesia (+0.11) and Australia (+0.06) rate above.
-- @why: Northern/Central Europeans are known as stricter reviewers; Singapore and Malaysia visitors are frequent regional travellers with high comparison standards.
-- @action: Run satisfaction deep-dives for these markets before increasing acquisition spend there.
WITH g AS (SELECT AVG(Rating) AS global_avg FROM fact_visit)
SELECT  Country,
        COUNT(*)                                          AS visits,
        ROUND(AVG(Rating), 3)                             AS avg_rating,
        ROUND(AVG(Rating) - (SELECT global_avg FROM g), 3) AS gap_vs_global
FROM vw_visit
GROUP BY Country
HAVING COUNT(*) >= 500
ORDER BY gap_vs_global;

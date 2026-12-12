/* ==========================================================================
   01_schema.sql  —  Jelajah Tourism Analytics : Star-schema DDL
   --------------------------------------------------------------------------
   Engine   : SQLite 3 (runs as-is). Also valid on MySQL 8 / PostgreSQL with
              the minor tweaks noted inline (e.g. TEXT -> VARCHAR).
   Design   : One fact table (fact_visit) surrounded by conformed dimensions.
              This is the same model that is imported into Power BI.

        dim_continent ─< dim_region ─< dim_country ─< dim_city
                                            │
                                         dim_user ─┐
        dim_attraction_type ─< dim_attraction ──── fact_visit ── dim_visit_mode
   ========================================================================== */

DROP VIEW  IF EXISTS vw_visit;
DROP TABLE IF EXISTS fact_visit;
DROP TABLE IF EXISTS dim_user;
DROP TABLE IF EXISTS dim_attraction;
DROP TABLE IF EXISTS dim_attraction_type;
DROP TABLE IF EXISTS dim_visit_mode;
DROP TABLE IF EXISTS dim_city;
DROP TABLE IF EXISTS dim_country;
DROP TABLE IF EXISTS dim_region;
DROP TABLE IF EXISTS dim_continent;
DROP TABLE IF EXISTS data_quality_log;

-- ---------------------------------------------------------------- geography
CREATE TABLE dim_continent (
    ContinentId   INTEGER PRIMARY KEY,
    Continent     TEXT    NOT NULL
);

CREATE TABLE dim_region (
    RegionId      INTEGER PRIMARY KEY,
    Region        TEXT    NOT NULL,
    ContinentId   INTEGER NOT NULL REFERENCES dim_continent(ContinentId)
);

CREATE TABLE dim_country (
    CountryId     INTEGER PRIMARY KEY,
    Country       TEXT    NOT NULL,
    RegionId      INTEGER NOT NULL REFERENCES dim_region(RegionId)
);

CREATE TABLE dim_city (
    CityId        INTEGER PRIMARY KEY,
    CityName      TEXT    NOT NULL,
    CountryId     INTEGER NOT NULL REFERENCES dim_country(CountryId)
);

-- ---------------------------------------------------------------- products
CREATE TABLE dim_attraction_type (
    AttractionTypeId INTEGER PRIMARY KEY,
    AttractionType   TEXT    NOT NULL
);

CREATE TABLE dim_attraction (
    AttractionId       INTEGER PRIMARY KEY,
    Attraction         TEXT    NOT NULL,
    AttractionTypeId   INTEGER NOT NULL REFERENCES dim_attraction_type(AttractionTypeId),
    AttractionType     TEXT,
    AttractionCityId   INTEGER REFERENCES dim_city(CityId),   -- remapped (see 02_data_cleaning.sql)
    AttractionCityName TEXT,
    AttractionAddress  TEXT
);

CREATE TABLE dim_visit_mode (
    VisitModeId   INTEGER PRIMARY KEY,
    VisitMode     TEXT    NOT NULL
);

-- ---------------------------------------------------------------- customers
CREATE TABLE dim_user (
    UserId              INTEGER PRIMARY KEY,
    ContinentId         INTEGER REFERENCES dim_continent(ContinentId),
    RegionId            INTEGER REFERENCES dim_region(RegionId),
    CountryId           INTEGER REFERENCES dim_country(CountryId),
    CityId              INTEGER,
    CityCountryMismatch INTEGER DEFAULT 0   -- 1 = source city sits in another country
);

-- ---------------------------------------------------------------- fact
CREATE TABLE fact_visit (
    TransactionId  INTEGER PRIMARY KEY,
    UserId         INTEGER NOT NULL REFERENCES dim_user(UserId),
    AttractionId   INTEGER NOT NULL REFERENCES dim_attraction(AttractionId),
    VisitMode      INTEGER NOT NULL REFERENCES dim_visit_mode(VisitModeId),
    VisitYear      INTEGER NOT NULL,
    VisitMonth     INTEGER NOT NULL CHECK (VisitMonth BETWEEN 1 AND 12),
    VisitDate      TEXT,                     -- ISO yyyy-mm-01 (DATE on MySQL/PG)
    Quarter        TEXT,
    Season         TEXT,                     -- Indonesian Dry (Apr-Oct) / Wet (Nov-Mar)
    Rating         INTEGER NOT NULL CHECK (Rating BETWEEN 1 AND 5),
    IsRepeatVisit  INTEGER DEFAULT 0,
    IsCovidPeriod  INTEGER DEFAULT 0
);

CREATE INDEX ix_fact_user       ON fact_visit(UserId);
CREATE INDEX ix_fact_attraction ON fact_visit(AttractionId);
CREATE INDEX ix_fact_date       ON fact_visit(VisitYear, VisitMonth);
CREATE INDEX ix_fact_mode       ON fact_visit(VisitMode);

-- ---------------------------------------------------------------- audit
CREATE TABLE data_quality_log (
    "Table"         TEXT,
    Issue           TEXT,
    "Rows Affected" INTEGER,
    "Action Taken"  TEXT
);

-- ---------------------------------------------------------------- analysis view
-- A denormalised view so analysts (and the Streamlit SQL playground) can
-- write short queries without repeating 7 joins every time.
CREATE VIEW vw_visit AS
SELECT  f.TransactionId, f.UserId, f.VisitYear, f.VisitMonth, f.VisitDate,
        f.Quarter, f.Season, f.Rating, f.IsRepeatVisit, f.IsCovidPeriod,
        m.VisitMode,
        a.AttractionId, a.Attraction, a.AttractionType, a.AttractionCityName,
        co.Continent, r.Region, c.Country
FROM fact_visit f
JOIN dim_visit_mode  m  ON m.VisitModeId  = f.VisitMode
JOIN dim_attraction  a  ON a.AttractionId = f.AttractionId
JOIN dim_user        u  ON u.UserId       = f.UserId
JOIN dim_country     c  ON c.CountryId    = u.CountryId
JOIN dim_region      r  ON r.RegionId     = u.RegionId
JOIN dim_continent   co ON co.ContinentId = u.ContinentId;

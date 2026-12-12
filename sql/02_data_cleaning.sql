/* ==========================================================================
   02_data_cleaning.sql  —  Data validation & cleaning rules (SQL edition)
   --------------------------------------------------------------------------
   The production cleaning runs in Python (src/preprocessing.py) so that it is
   unit-testable. This file expresses the SAME rules in SQL for two purposes:

     PART A  Reference transformations (what you'd run on a raw staging load
             in MySQL/PostgreSQL). Shown commented because the warehouse is
             already clean.
     PART B  Assertion queries. Each one MUST return 0 rows / 0 count on the
             cleaned warehouse. Run them after every reload as a quality gate.
   ========================================================================== */


/* ---------------------------------------------------------------- PART A --
   Reference transformations on a raw staging schema (stg_*)
   --------------------------------------------------------------------------

-- A1. Placeholder "-" rows (id 0) in lookups -> 'Unknown'
UPDATE stg_continent SET Continent = 'Unknown' WHERE Continent = '-';
UPDATE stg_region    SET Region    = 'Unknown' WHERE Region    = '-';
UPDATE stg_country   SET Country   = 'Unknown' WHERE Country   = '-';
UPDATE stg_mode      SET VisitMode = 'Unknown' WHERE VisitMode = '-';
UPDATE stg_city      SET CityName  = 'Unknown City' WHERE CityName IS NULL;

-- A2. Users with no city
UPDATE stg_user SET CityId = 0 WHERE CityId IS NULL;

-- A3. Rebuild user Region/Continent from the trusted Country hierarchy
UPDATE stg_user AS u
SET    RegionId    = c.RegionId,
       ContinentId = r.ContinentId
FROM   stg_country c JOIN stg_region r ON r.RegionId = c.RegionId
WHERE  c.CountryId = u.CountryId
  AND (u.RegionId <> c.RegionId OR u.ContinentId <> r.ContinentId);

-- A4. Attraction city codes 1/2/3 are LOCAL codes, not City.CityId
UPDATE stg_item SET AttractionCityId = CASE AttractionCityId
                                          WHEN 1 THEN 3013   -- Bali
                                          WHEN 2 THEN 3156   -- Malang
                                          WHEN 3 THEN 3296   -- Yogyakarta
                                       END;

-- A5. Keep only real attractions from Updated_Item (synthetic rows have
--     non-numeric type ids and no transactions)
DELETE FROM stg_updated_item
WHERE  AttractionId NOT IN (SELECT DISTINCT AttractionId FROM stg_transaction);

-- A6. Flag same-month repeat visits instead of deleting them
UPDATE stg_transaction AS t SET IsRepeatVisit = 1
WHERE EXISTS (SELECT 1 FROM stg_transaction t2
              WHERE t2.UserId = t.UserId AND t2.AttractionId = t.AttractionId
                AND t2.VisitYear = t.VisitYear AND t2.VisitMonth = t.VisitMonth
                AND t2.TransactionId < t.TransactionId);
---------------------------------------------------------------------------- */


/* ---------------------------------------------------------------- PART B --
   Quality gate: every query below should return 0
   ------------------------------------------------------------------------ */

-- B1. Ratings / months outside valid range
SELECT COUNT(*) AS invalid_values
FROM   fact_visit
WHERE  Rating NOT BETWEEN 1 AND 5 OR VisitMonth NOT BETWEEN 1 AND 12;

-- B2. Orphan foreign keys in the fact table
SELECT COUNT(*) AS orphan_rows
FROM   fact_visit f
LEFT JOIN dim_user       u ON u.UserId       = f.UserId
LEFT JOIN dim_attraction a ON a.AttractionId = f.AttractionId
LEFT JOIN dim_visit_mode m ON m.VisitModeId  = f.VisitMode
WHERE  u.UserId IS NULL OR a.AttractionId IS NULL OR m.VisitModeId IS NULL;

-- B3. Users whose geography hierarchy is inconsistent
SELECT COUNT(*) AS inconsistent_users
FROM   dim_user u
JOIN   dim_country c ON c.CountryId = u.CountryId
JOIN   dim_region  r ON r.RegionId  = c.RegionId
WHERE  u.RegionId <> c.RegionId OR u.ContinentId <> r.ContinentId;

-- B4. Attractions that point to a non-Indonesian city (the original bug)
SELECT COUNT(*) AS wrong_city
FROM   dim_attraction a
JOIN   dim_city c ON c.CityId = a.AttractionCityId
WHERE  c.CountryId <> 101;           -- 101 = Indonesia

-- B5. NULLs in mandatory columns
SELECT COUNT(*) AS null_values
FROM   fact_visit
WHERE  UserId IS NULL OR AttractionId IS NULL OR Rating IS NULL OR VisitMode IS NULL;

-- B6. Audit trail of every fix applied by the pipeline
SELECT * FROM data_quality_log;

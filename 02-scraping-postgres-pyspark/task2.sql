-- Creating the table
CREATE TABLE IF NOT EXISTS "properties" (
    "property_id" SERIAL PRIMARY KEY,
    "type" VARCHAR(255) NOT NULL,
    "price" bigint NOT NULL,
    "location" VARCHAR(255) NOT NULL,
    "baths" smallint,
    "area" float(2),
    "purpose" VARCHAR(255) NOT NULL,
    "beds" smallint,
    "creation_date" TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "number_amenities" smallint,
    "area_index" smallint,
    "percent_change" float(2),
    "six_month" bigint,
    "twelve_month" bigint,
    "twentyfour_month" bigint,
    "company" VARCHAR(255),
    "company_status" VARCHAR(255),
    "description" VARCHAR(5000)
);

\copy properties FROM 'data.csv' DELIMITER ',' CSV HEADER;
SELECT * FROM properties;


-- 1NF Checking
SELECT COUNT(*) FROM properties;
SELECT COUNT(*) FROM (SELECT DISTINCT * FROM properties) AS t;
-- there are no duplicates in the table properties as each has 253 rows.



-- -- 2NF Verification of the tables
SELECT * FROM properties;
-- Creating new table "area"
CREATE TABLE areas
AS SELECT DISTINCT area, type, location, purpose, area_index, percent_change
FROM properties;
-- adding primary key to the table "areas"
ALTER TABLE areas ADD PRIMARY KEY (area);
-- checking the table "areas"
SELECT * FROM areas;
-- Drop the columns that are not needed
ALTER TABLE properties
    DROP COLUMN type,
    DROP COLUMN location,
    DROP COLUMN purpose,
    DROP COLUMN area_index,
    DROP COLUMN percent_change;
-- checking the table properties
SELECT * FROM properties; -- Table properties is in 2NF
-- checking the table area for 2NF
SELECT * FROM areas; -- Table area is in 2NF
-- All tables are in 2NF



-- -- 3NF Verification of the tables
-- 3NF Checking of area table
SELECT * FROM areas;

-- Creating new table "area_index"
CREATE TABLE area_indexes
AS SELECT DISTINCT area_index, percent_change FROM areas;
-- adding primary key to the table "area_indexes"
ALTER TABLE area_indexes ADD PRIMARY KEY (area_index);
-- checking the table area_index
SELECT * FROM area_indexes; -- Table area_index is in 3NF

-- Creating new table "locations"
CREATE TABLE locations
AS SELECT DISTINCT location, type, purpose FROM areas;
-- adding primary key to the table "locations"
ALTER TABLE locations ADD PRIMARY KEY (location);
-- checking the table locations
SELECT * FROM locations; -- Table locations is in 3NF
-- Drop the columns that are not needed
ALTER TABLE areas
    DROP COLUMN type,
    DROP COLUMN purpose,
    DROP COLUMN percent_change;
-- checking the table area
SELECT * FROM areas; -- Table area is in 3NF

-- 3NF Checking of properties table
SELECT * FROM properties;

-- Creating new table "companies"
CREATE TABLE companies
AS SELECT DISTINCT company, company_status FROM properties
WHERE company IS NOT NULL;
-- adding primary key to the table "companies"
ALTER TABLE companies ADD PRIMARY KEY (company);
-- checking the table companies
SELECT * FROM companies; -- Table companies is in 3NF
-- Drop the columns that are not needed
ALTER TABLE properties
    DROP COLUMN company_status;
-- checking the table properties
SELECT * FROM properties;
-- All tables are in 3NF



-- Adding foreign keys to the tables
-- Foreign key for table properties to table area
ALTER TABLE properties
ADD CONSTRAINT fk_area
FOREIGN KEY (area)
REFERENCES areas(area)
ON DELETE CASCADE;

-- Foreign key for table properties to table companies
ALTER TABLE properties
ADD CONSTRAINT fk_company
FOREIGN KEY (company)
REFERENCES companies(company)
ON DELETE CASCADE;

-- Foreign key for table areas to table area_indexes
ALTER TABLE areas
ADD CONSTRAINT fk_area_index
FOREIGN KEY (area_index)
REFERENCES area_indexes(area_index)
ON DELETE CASCADE;

-- Foreign key for table areas to table locations
ALTER TABLE areas
ADD CONSTRAINT fk_location
FOREIGN KEY (location)
REFERENCES locations(location)
ON DELETE CASCADE;

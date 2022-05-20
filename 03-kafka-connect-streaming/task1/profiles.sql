DROP TABLE IF EXISTS profiles;

-- Creating the profiles table
CREATE TABLE profiles(
user_id               SERIAL PRIMARY KEY NOT NULL,
public                VARCHAR(20) NOT NULL,
completion_percentage SMALLINT NOT NULL,
gender                VARCHAR(20) NOT NULL ,
region                VARCHAR(255),
last_login            TIMESTAMP NOT NULL,
registration          TIMESTAMP NOT NULL,
AGE                   SMALLINT NOT NULL
);

\copy profiles FROM 'dataset/soc-pokec-profiles-sub.csv' DELIMITER ',' CSV HEADER;

SELECT * FROM profiles;


-- Run the following queries after creating the Kafka Connect JDBC Sink Connector
-- Adding foreign keys to the table relationships
SELECT * FROM relationships;

ALTER TABLE relationships
    ADD CONSTRAINT fk_v1
        FOREIGN KEY (v1)
            REFERENCES profiles (user_id)
            ON DELETE CASCADE;


ALTER TABLE relationships
    ADD CONSTRAINT fk_v2
        FOREIGN KEY (v2)
            REFERENCES profiles (user_id)
            ON DELETE CASCADE;

SELECT * FROM relationships;

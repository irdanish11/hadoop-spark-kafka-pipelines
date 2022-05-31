# Hadoop, Spark and Kafka data pipelines

Three end-to-end data pipelines, each built on a different processing engine and data store:

1. **Batch cleansing with Hadoop Streaming → MongoDB**: 1.4 million air-quality readings cleaned by three MapReduce jobs, then queried and charted.
2. **Web scraping → normalised PostgreSQL → PySpark**: property listings scraped into a 3NF schema and analysed with Spark (and a pandas twin).
3. **Streaming with Kafka Connect → PostgreSQL → live graph dashboard**: a social graph streamed through Kafka Connect into PostgreSQL while a Dash dashboard re-runs graph algorithms on the growing graph.

Built for the Big Data Analytics course of my MS in Data Science (FAST-NUCES, spring 2022). We worked in pairs: I designed and wrote all of the code, and my partner wrote the reports.

<img src="docs/architecture.drawio.svg" alt="The three pipelines: Hadoop Streaming to MongoDB; scraper to PostgreSQL to PySpark; micro-batch producer to Kafka Connect to PostgreSQL to a Dash dashboard">

---

## 1. Batch cleansing: Hadoop Streaming → MongoDB

Folder: [`01-hadoop-mongodb`](01-hadoop-mongodb)

**Data.** Bristol air-quality readings from 18 monitoring stations: 1,408,379 rows × 23 columns, 238 MB, semicolon-separated (from [Open Data Bristol](https://opendata.bristol.gov.uk/)).

**Cleansing** (`task1/hadoop`). Three Hadoop Streaming jobs with Python mappers and reducers (Hadoop 3.2.1; Python 2.7 inside the Hadoop container):

| Job | What it does |
|---|---|
| `a` | Drop readings before 2010 |
| `b` | Drop records with an empty SiteID, or whose SiteID doesn't match its location in the 18-station dictionary |
| `c` | Write `NaN` into empty fields |

Each mapper tags every line with a key: `1` for the header, `2` to keep, `3` to drop. Hadoop sorts keys in the shuffle, so the header always comes out first, and a single generic reducer (print everything except key 3) serves all three jobs. `task1/python` holds pandas versions of the same steps for cross-checking; `b.py` also prints the line numbers of every rejected record, which a Streaming mapper can't do without polluting its output.

**Queries** (`task2`). The data is loaded into MongoDB with `mongoimport` and queried with `find` and `aggregate` pipelines; results are in `task2/results`. For example, between 2010 and 2019 Rupert Street had the highest average 08:00 pollution (NO₂ 105.6, NO 253.3 µg/m³), and the highest single NO reading between 2000 and 2019 was 1,231 µg/m³, also at Rupert Street.

**Charts** (`task3`): average SO₂ and CO per year, average NO₂ and NO by location at 08:00, and the share of monitors still operating.

**Running it.** Put `bristol-air-quality-data.csv` in `01-hadoop-mongodb/data/`. `commands.sh` lists the Docker, `mongoimport` and `hadoop jar` commands used, plus a local `cat | mapper | sort | reducer` test.

## 2. Scraping → normalised PostgreSQL → PySpark

Folder: [`02-scraping-postgres-pyspark`](02-scraping-postgres-pyspark)

**Scraping** (`task1.py`). Listing pages are paginated with `requests` + BeautifulSoup; each property page is rendered in headless Chrome (Selenium) and parsed. The scraper collected all 252 house listings for one Islamabad sector from zameen.com, with 17 features each. Prices given in lakh, crore or arab are converted to rupees, and relative dates ("added 3 weeks ago") to timestamps. Requests are spaced 1 second apart. The scraped data is not included in this repository.

**Schema** (`task2.sql`, `ERD.png`). The flat table is normalised step by step to 3NF: partial dependencies on `area` move to `areas`, and the transitive dependencies `area_index → percent_change`, `location → {type, purpose}` and `company → company_status` move to their own tables. The result is 5 tables linked by foreign keys.

**Analysis** (`task3-spark.py`, `task3-python.py`). Six pricing questions (biggest gains and losses against the price a year earlier, most and least expensive per kanal, listings unsold for over a year, and price per kanal by plot size over time) are answered twice: with PySpark RDD transformations and with pandas, so the outputs can be compared. Across all listings the asking price averaged 1.37 times the area's price index from twelve months earlier. `plots/` has the charts and `screenshots/` the console output. `Dockerfile_pyspark` and `Dockerfile_pyspark_light` build PySpark runtime images.

**Running it.**

```shell
python task1.py                          # writes data.csv
psql -d assignment2 -f task2.sql         # run from this folder; loads data.csv and builds the schema
spark-submit task3-spark.py              # or: python task3-python.py
```

## 3. Streaming: Kafka Connect → PostgreSQL → live graph dashboard

Folder: [`03-kafka-connect-streaming`](03-kafka-connect-streaming)

**Data.** The [Pokec social network](https://snap.stanford.edu/data/soc-Pokec.html) from SNAP: 1.6 million user profiles with 59 attributes, and the friendship edge list.

**Ingestion** (`task1`):

- `process-profiles.py` streams the gzipped profiles, keeps the 8 always-populated columns, encodes them and writes a CSV that `profiles.sql` loads into a `profiles` table.
- `stream-relationships.py` emulates a stream: it reads the edge list and writes a CSV file of 100 edges into the spool folder about once a second.
- A Kafka Connect **SpoolDir CSV source** (`topic-create-csv-producer.sh`) picks up each file, casts the fields to integers and publishes them to the topic `relationships_00` as Avro, with the schema in Schema Registry. Processed files are moved to `processed/`, rejected ones to `error/`.
- A **JDBC sink** (`postgres-sink.sh`) upserts the records into a `relationships` table keyed on `relationship_id`, so a replayed message overwrites its row instead of duplicating it. Foreign keys then link both ends of each edge to `profiles`.

**Graph mining** (`task2`): closeness centrality, Louvain communities, triangle counts, Weisfeiler-Lehman colour refinement and connected components with scikit-network.

**Dashboard** (`task3`). A Plotly Dash app re-queries PostgreSQL every 5 seconds, rebuilds the graph from the edges received so far, re-runs the algorithms and redraws 7 charts: privacy and gender of the users present, age and profile-completion histograms, the closeness distribution, and Louvain and Weisfeiler-Lehman label counts.

<img src="03-kafka-connect-streaming/task3/screenshots/6.png" width="600" alt="Louvain community sizes in one dashboard snapshot">

**Running it.**

1. Download `soc-pokec-profiles.txt.gz` and `soc-pokec-relationships.txt.gz` into `03-kafka-connect-streaming/dataset/`.
2. Start the Confluent Platform stack: `cd compose && docker compose up -d` (ZooKeeper, broker, Schema Registry, Kafka Connect with the SpoolDir and JDBC plugins, Control Center, ksqlDB).
3. Load the profiles: `cd task1 && python process-profiles.py`, then from `03-kafka-connect-streaming` run the table and `\copy` part of `task1/profiles.sql` with `psql`.
4. Create the connectors: `bash task1/topic-create-csv-producer.sh` and `POSTGRES_PASSWORD=... bash task1/postgres-sink.sh`. The sink reads `POSTGRES_URL`, `POSTGRES_USER` and `POSTGRES_PASSWORD` from the environment.
5. Start streaming: `cd task1 && python stream-relationships.py`. Once the `relationships` table exists, run the foreign-key part of `profiles.sql`.
6. Start the dashboard from `03-kafka-connect-streaming`: `PYTHONPATH=. python task3/d.py`, then open `http://127.0.0.1:8050`. The Python scripts connect as user `postgres`; set `PGPASSWORD` if your server needs a password.

`task1/consume-topic.sh` prints the latest message on the topic with `kcat`, and `task1/clean-relationships.sql` empties the table between runs.

---

## Credits

- `compose/docker-compose.yml` is based on Confluent's [cp-all-in-one](https://github.com/confluentinc/cp-all-in-one) (Confluent Platform 7.1.1), with the SpoolDir and JDBC connectors installed and a spool-folder mount added.
- Connectors: [jcustenborder/kafka-connect-spooldir](https://github.com/jcustenborder/kafka-connect-spooldir) and [Confluent JDBC](https://github.com/confluentinc/kafka-connect-jdbc).
- Datasets: Open Data Bristol (air quality) and SNAP (Pokec: L. Takac and M. Zabovsky, *Data Analysis in Public Social Networks*, 2012).
- The Hadoop Streaming reducer follows the common `itertools.groupby` pattern; the live dashboard follows Dash's `dcc.Interval` example.

## Limitations

- These are coursework-scale runs. The streaming pipeline was exercised on a sample of the edge list (a few thousand edges), not the full graph, and no throughput or timing figures were recorded.
- The MongoDB queries and charts use the raw (comma-converted) air-quality file rather than the output of the Hadoop jobs.
- The 3NF design uses `area` as a key because it works for this dataset; a production schema would use surrogate keys.
- The dashboard recomputes every metric on each refresh, which is fine for a demo but would not scale.

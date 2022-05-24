#!/bin/bash
# JDBC sink: topic relationships_00 -> PostgreSQL table "relationships" (upsert on relationship_id).
# Connection details come from the environment; never write credentials into this file.
: "${POSTGRES_URL:=jdbc:postgresql://host.docker.internal:5432/postgres}"
: "${POSTGRES_USER:=postgres}"
: "${POSTGRES_PASSWORD?Set POSTGRES_PASSWORD (it may be empty for local trust auth)}"
export POSTGRES_URL POSTGRES_USER POSTGRES_PASSWORD

python3 -c '
import json, os
print(json.dumps({
    "connector.class": "io.confluent.connect.jdbc.JdbcSinkConnector",
    "connection.url": os.environ["POSTGRES_URL"],
    "connection.user": os.environ["POSTGRES_USER"],
    "connection.password": os.environ["POSTGRES_PASSWORD"],
    "tasks.max": "1",
    "topics": "relationships_00",
    "auto.create": "true",
    "auto.evolve": "true",
    "pk.mode": "record_value",
    "pk.fields": "relationship_id",
    "insert.mode": "upsert",
    "table.name.format": "relationships",
}))' | curl -X PUT http://localhost:8083/connectors/sink-postgres-test-00/config \
    -H "Content-Type: application/json" \
    -d @-

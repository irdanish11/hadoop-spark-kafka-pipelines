#!/bin/bash

curl -i -X PUT -H "Accept:application/json" \
     -H "Content-Type:application/json" http://localhost:8083/connectors/source-csv-relationships-00/config \
     -d '{
         "connector.class": "com.github.jcustenborder.kafka.connect.spooldir.SpoolDirCsvSourceConnector",
         "topic": "relationships_00",
         "input.path": "/data/unprocessed",
         "finished.path": "/data/processed",
         "error.path": "/data/error",
         "input.file.pattern": ".*\\.csv",
         "schema.generation.enabled": "true",
         "schema.generation.key.fields": "relationship_id",
         "csv.first.row.as.header": "true",
         "transforms":"castTypes",
         "transforms.castTypes.type":"org.apache.kafka.connect.transforms.Cast$Value",
         "transforms.castTypes.spec":"relationship_id:int32,v1:int32,v2:int32"
     }'







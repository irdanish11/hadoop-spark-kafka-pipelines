

kcat -C -b localhost:9092 -t relationships_00 -r http://0.0.0.0:8081 -p 0 -o -1 -s value=avro -e | jq

# Run from this folder, with the dataset CSVs in ./data

# MongoDB container
docker run -d -p 27017:27017 -v "$PWD/data":/myfiles/tmp mongo

# entry to shell of container
docker exec -it <mongo_container_id> bash

# create db using csv
mongoimport --type csv -d AirQuality -c BAQ --headerline --drop myfiles/tmp/bristol-air-quality-data.csv

# running hadoop container
docker run -i -d -p 9870:8088 -v "$PWD/task1/hadoop":/myfiles/tmp musadac/hadoopdatascience

# visit Hadoop GUI
# http://localhost:9870/dfshealth.html#tab-overview

# running mapper and reducer
hadoop jar /usr/local/hadoop/share/hadoop/tools/lib/hadoop-streaming-3.2.1.jar -file /usr/local/hadoop/testing/mapper.py -mapper mapper.py -file /usr/local/hadoop/testing/reducer.py -reducer reducer.py -input /input -output /dir_name

# getting output
hadoop fs -getmerge /dir_name /usr/local/hadoop/testing/output.txt

# run mapper and reducer locally
cat name_of_file.txt | python mapper.py | sort -k1,1 | python reducer.py



db.BAQ.aggregate([
            	{$match: {"Date Time": {$gt: "2019-01-01", $lt: "2019-12-31"}, Time: {$gt: "07:00:00+00:00", $lt: "09:00:00+00:00"}}},
            	{$group: {_id: "$Location", avgNO2: {$avg: "$NO2"}, avgNO: {$avg: "$NO"}}}
            	])


db.BAQ.aggregate([
            	{$match: {"Date Time": {$gt: "2000-01-01", $lt: "2019-12-31"}, SO2: {$type: "double"}, CO: {$type: "double"}}},
            	{$group: {_id: "$Location", avgSO2: {$avg: "$SO2"}, avgCO: {$avg: "$CO"}}}
            	])

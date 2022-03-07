
db.BAQ.aggregate([
            	{$match: {"Date Time": {$gt: "2000-01-01", $lt: "2019-12-31"}, NO2: {$type: "double"}, NO: {$type: "double"}}},
            	{$group: {_id: "$Location", "maxNO": {$max: "$NO"}, "maxNO2": {$max: "$NO2"}}}
            	])

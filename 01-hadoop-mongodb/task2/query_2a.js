

db.BAQ.find({CO: {$type: "double"}},
			{_id: 0, NOx: 0, NO2: 0, NO: 0, PM10: 0, NVPM10: 0, VPM10:0, 
             NVPM2: 0, PM2: 0, VPM2: 0, O3: 0, SO2: 0, Temperature: 0, 
             RH: 0, "Air Pressure": 0, geo_point_2d: 0, DateStart: 0, 
             DateEnd: 0, Current: 0, "Instrument Type" : 0, Time: 0}).sort({CO:-1}).limit(1)

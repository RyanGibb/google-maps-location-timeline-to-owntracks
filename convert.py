#!/usr/bin/python
import json
import datetime
import pandas as pd
import time
import os

output = []
for r in json.load(open('/home/ryan/timeline/Timeline.json'))['semanticSegments']:
    if 'timelinePath' in r:
        for point in r['timelinePath']:
            latlng = point['point'].replace('°', '').split(',')
            output.append({
                'latitude': float(latlng[0]),
                'longitude': float(latlng[1].strip()),
                'timestamp': datetime.datetime.fromisoformat(point['time'])
            })

df_gps = pd.DataFrame(output)
del output

print('There are {:,} rows in the location history dataset'.format(len(df_gps)))

output_folder = "output"

df_gps['timestamp'] = pd.to_datetime(df_gps['timestamp'], format='ISO8601', utc=True)

owntracks = df_gps.rename(columns={'latitude': 'lat', 'longitude': 'lon', 'accuracyMeters': 'acc', 'altitudeMeters': 'alt', 'verticalAccuracy': 'vac'})
owntracks['tst'] = (owntracks['timestamp'].astype(int) / 10**9)

files = {}

years = df_gps['timestamp'].dt.year.agg(['min', 'max'])

if not os.path.exists(output_folder):
    os.makedirs(output_folder)

for year in range(years['min'], years['max'] + 1):
    for month in range(1, 13):
        files[f"{year}-{month}"] = open(f"{output_folder}/{year}-{str(month).rjust(2, '0')}.rec", 'w')

tracker_id = 'ry'

try:
    for index, row in owntracks.iterrows():
        d = row.to_dict()
        record = {
            '_type': 'location',
            'tid': tracker_id
        }
        record['tst'] = int(time.mktime(d['timestamp'].timetuple()))

        for key in ['lat', 'lon']:
            if key in row and not pd.isnull(row[key]):
                record[key] = row[key]
        for key in ['acc', 'alt', 'vac']:
            if key in row and not pd.isnull(row[key]):
                record[key] = int(row[key])

        timestamp = row['timestamp'].strftime("%Y-%m-%dT%H:%M:%SZ")
        line = f"{timestamp}\t*                 \t{json.dumps(record, separators=(',', ':'))}\n"
        files[f"{d['timestamp'].year}-{d['timestamp'].month}"].write(line)
finally:
    for key, file in files.items():
        file.flush()
        file.close()


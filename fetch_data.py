import os
import time
import argparse
from datetime import datetime, timedelta
import requests
import pandas as pd
from dotenv import load_dotenv



'lon': lon,
'dt': int(dt.timestamp()),
'appid': OWM_KEY,
'units': 'metric'
}
r = requests.get(ONECALL_URL, params=params, timeout=15)
r.raise_for_status()
return r.json()




def main():
p = argparse.ArgumentParser()
p.add_argument('--lat', type=float, required=True)
p.add_argument('--lon', type=float, required=True)
p.add_argument('--hours', type=int, default=48, help='How many past hours to pull (max depends on API)')
p.add_argument('--out', type=str, default='data/weather_history.csv')
args = p.parse_args()


os.makedirs(os.path.dirname(args.out), exist_ok=True)


now = datetime.utcnow()
rows = []


# OpenWeatherMap timemachine allows fetching for a given timestamp (past), typically up to 5 days back per call.
# We'll step backwards by 24h windows to collect hourly data.
hours_to_pull = args.hours
for h in range(0, hours_to_pull, 24):
ts = now - timedelta(hours=h)
try:
j = fetch_hourly(args.lat, args.lon, ts)
except Exception as e:
print('Fetch failed for', ts, e)
time.sleep(1)
continue


hourly = j.get('hourly', [])
for hr in hourly:
rows.append({
'dt': datetime.utcfromtimestamp(hr['dt']),
'temp': hr.get('temp'),
'feels_like': hr.get('feels_like'),
'pressure': hr.get('pressure'),
'humidity': hr.get('humidity'),
'wind_speed': hr.get('wind_speed'),
'clouds': hr.get('clouds'),
})
time.sleep(1) # be kind to API


if not rows:
print('No rows fetched')
return


df = pd.DataFrame(rows).drop_duplicates('dt').sort_values('dt')
df.to_csv(args.out, index=False)
print('Saved', args.out)




if __name__ == '__main__':
main()

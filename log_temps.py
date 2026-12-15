import csv, sys, time
from datetime import datetime
from zoneinfo import ZoneInfo
import requests

LAT, LON = 35.10, -106.37          # approx. center of ZIP 87008
CSV_FILE = "daily_temps.csv"
HEADER = ["date", "high_F", "low_F", "precip_in"]

URL = (
    "https://api.open-meteo.com/v1/forecast"
    f"?latitude={LAT}&longitude={LON}"
    "&daily=temperature_2m_max,temperature_2m_min,precipitation_sum"
    "&temperature_unit=fahrenheit&precipitation_unit=inch"
    "&timezone=America%2FDenver&past_days=14&forecast_days=1"
)

def fetch():
    for wait in (0, 15, 45, 120, 240):
        time.sleep(wait)
        r = requests.get(URL, timeout=30)
        if r.status_code == 200:
            return r.json()["daily"]
        print(f"HTTP {r.status_code}: {r.text[:300]}")
    return None

daily = fetch()
if daily is None:
    sys.exit("Open-Meteo unavailable; will retry on the next scheduled run.")

today = datetime.now(ZoneInfo("America/Denver")).strftime("%Y-%m-%d")

with open(CSV_FILE, newline="") as f:
    rows = {r[0]: r for r in csv.reader(f) if r and r[0] != "date"}

added = []
for i, d in enumerate(daily["time"]):
    if d >= today or d in rows:     # skip today (incomplete) and logged days
        continue
    rows[d] = [d, daily["temperature_2m_max"][i],
               daily["temperature_2m_min"][i], daily["precipitation_sum"][i]]
    added.append(d)

if added:
    with open(CSV_FILE, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(HEADER)
        for d in sorted(rows):
            w.writerow(rows[d])
    print("Logged:", ", ".join(added))
else:
    print("Nothing new to log")
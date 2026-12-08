import csv, os, sys, time
import requests

LAT, LON = 35.10, -106.37          # approx. center of ZIP 87008
CSV_FILE = "daily_temps.csv"

URL = (
    "https://api.open-meteo.com/v1/forecast"
    f"?latitude={LAT}&longitude={LON}"
    "&daily=temperature_2m_max,temperature_2m_min,precipitation_sum"
    "&temperature_unit=fahrenheit&precipitation_unit=inch"
    "&timezone=America%2FDenver&past_days=1&forecast_days=1"
)

def fetch():
    for wait in (0, 10, 30, 90):
        time.sleep(wait)
        r = requests.get(URL, timeout=30)
        if r.status_code == 200:
            d = r.json()["daily"]
            # Index 0 is yesterday (a complete midnight-to-midnight day)
            return [d["time"][0], d["temperature_2m_max"][0],
                    d["temperature_2m_min"][0], d["precipitation_sum"][0]]
        print(f"HTTP {r.status_code}: {r.text[:200]}")
    return None

row = fetch()
if row is None:
    sys.exit("Open-Meteo unavailable; will retry on the next scheduled run.")

with open(CSV_FILE, newline="") as f:
    logged = {r[0] for r in csv.reader(f)}
if row[0] in logged:
    print("Already logged", row[0])
else:
    with open(CSV_FILE, "a", newline="") as f:
        csv.writer(f).writerow(row)
    print("Logged", row)

"""
fetch_data.py - download one year of hourly air quality data for central Cairo.

Where the data comes from
-------------------------
Open-Meteo's air quality API (https://open-meteo.com/en/docs/air-quality-api),
which serves the Copernicus Atmosphere Monitoring Service (CAMS) forecast and
reanalysis data. No API key is needed and the data is free for non-commercial use.

Location: central Cairo (30.0444 N, 31.2357 E).
Period:   1 January 2025 to 31 December 2025, hour by hour, in Cairo local time.

Run:  python fetch_data.py
Out:  data/cairo_air_2025_hourly.csv
"""
import csv
import json
import os
import urllib.parse
import urllib.request

API = "https://air-quality-api.open-meteo.com/v1/air-quality"
LATITUDE = 30.0444
LONGITUDE = 31.2357
START = "2025-01-01"
END = "2025-12-31"
OUT = os.path.join("data", "cairo_air_2025_hourly.csv")

# The four pollutants the analysis uses. NO2 is the one that tracks traffic.
VARIABLES = ["pm2_5", "pm10", "nitrogen_dioxide", "ozone"]


def download():
    params = {
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "hourly": ",".join(VARIABLES),
        "start_date": START,
        "end_date": END,
        "timezone": "Africa/Cairo",
    }
    url = API + "?" + urllib.parse.urlencode(params)
    request = urllib.request.Request(url, headers={"User-Agent": "cairo-air-project/1.0"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)


def main():
    payload = download()
    hourly = payload["hourly"]
    times = hourly["time"]

    os.makedirs("data", exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["time"] + VARIABLES)
        for index, stamp in enumerate(times):
            row = [stamp] + [hourly[name][index] for name in VARIABLES]
            writer.writerow(row)

    print(f"wrote {len(times)} hourly rows to {OUT}")


if __name__ == "__main__":
    main()

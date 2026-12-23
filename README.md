# Cairo air quality: does the city's air follow the traffic clock?

One year of hourly air pollution data for central Cairo (2025), used to answer one
question: **does the daily rhythm of the city's air look like traffic?**

![PM2.5 by month across the year.](outputs/pm25_by_month.png)

*PM2.5 by month across the year of hourly data.*

Nitrogen dioxide (NO2) is produced mostly by vehicle engines, so its shape through the
day is a fingerprint of traffic. PM2.5 (fine dust) comes from traffic, industry,
construction and burning, and stays in the air longer.

## The short answer

Partly, and less sharply than expected.

- NO2 peaks at **20:00** on working days at **45.0 ug/m3**, and drops to **15 ug/m3** in
  the mid-afternoon. The quietest stretch of the night (02:00-04:00) averages
  **31.4 ug/m3**, so the peak is only about **1.4 times** the night level.
- Working days and the weekend separate clearly: on Friday and Saturday the same
  evening climb is lower all the way through (weekend peak **40.8 ug/m3** at midnight,
  and the evening rise starts about two hours later).
- The morning rush does not show up as a separate peak. The curve is dominated by the
  evening build-up and by the shallow night-time layer that traps what is emitted.
- Fine dust is the bigger problem: **346 of 365 days** had an average PM2.5 above the
  WHO 24-hour guideline of 15 ug/m3. The worst month was **January (36.4 ug/m3)**.
- Daily NO2 and daily PM2.5 move together (correlation **0.70**), which is what you
  would expect if traffic is a large share of both.

## The data

- **Source:** [Open-Meteo air quality API](https://open-meteo.com/en/docs/air-quality-api),
  which serves Copernicus Atmosphere Monitoring Service (CAMS) data. Free, no API key.
- **Place:** central Cairo (30.0444 N, 31.2357 E).
- **Period:** 1 January 2025 to 31 December 2025, hour by hour, in Cairo local time -
  **8,760 rows**, four pollutants (PM2.5, PM10, NO2, ozone).
- **Included in the repo:** `data/cairo_air_2025_hourly.csv`, so the analysis runs
  without downloading anything.

## How to run it

```
pip install -r requirements.txt
python analysis.py
```

That prints the numbers and writes the charts and CSVs into `outputs/`.

To refresh the data from the API (optional, the CSV is already here):

```
python fetch_data.py
```

## What each file does

| File | What it does |
|---|---|
| `fetch_data.py` | Downloads the year of hourly data from Open-Meteo and writes the CSV. |
| `data/cairo_air_2025_hourly.csv` | The data: one row per hour, four pollutants. |
| `analysis.py` | Builds the hourly profile (working day vs weekend), the monthly summary, the WHO comparison and the three charts. |
| `outputs/hourly_profile.csv` | Average of each pollutant for every hour, split by day type. |
| `outputs/monthly_summary.csv` | Average PM2.5 and NO2 per month, plus days above the WHO guideline. |
| `outputs/*.png` | NO2 through the day, PM2.5 by month, and daily NO2 against daily PM2.5. |

## Method

1. Load the CSV and derive hour, date, month and day of week from the timestamp.
2. Label Friday and Saturday as the weekend (the Egyptian working week runs Sunday to
   Thursday) and average each pollutant for every hour of the day in each of the two groups.
3. Average each day, then each month, and count the days whose daily mean PM2.5 is above
   the WHO 24-hour guideline of 15 ug/m3.
4. Compare daily NO2 with daily PM2.5 across the year to see how much they move together.

## Caveats worth knowing

- These are **modelled concentrations on roughly an 11 km grid**, not measurements from a
  street-level sensor. They are good for the shape of a day and a year, not for the air on
  one particular street.
- NO2 as a traffic marker is an inference from chemistry, not a traffic count. A real
  traffic dataset would make the question much sharper.
- One year is enough to describe 2025, not enough to call it a trend.

## Notes

- The code is plain on purpose: no classes, a handful of group-bys, comments where the
  reasoning is not obvious.
- Charts are written to files rather than shown on screen, so the script runs on a machine
  with no display.

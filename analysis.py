"""
analysis.py - does Cairo's air pollution follow the traffic clock?

The question
------------
Nitrogen dioxide (NO2) is mostly produced by vehicle engines, so its shape over the
day is a fingerprint of traffic. PM2.5 (fine dust) comes from traffic, industry,
construction and burning, and hangs around longer. If Cairo's air follows the
traffic clock, NO2 should show morning and evening peaks on working days and a
flatter, later curve on the weekend.

Input:  data/cairo_air_2025_hourly.csv   (8760 hourly rows for 2025)
Output: outputs/hourly_profile.csv       (average pollution by hour, weekday vs weekend)
        outputs/monthly_summary.csv      (average PM2.5 and NO2 by month)
        outputs/summary.md               (the numbers quoted in the README)
        outputs/*.png                    (three charts)

Run:  python analysis.py
"""
import os

import matplotlib

matplotlib.use("Agg")  # we only save PNG files, so no screen is needed
import matplotlib.pyplot as plt
import pandas as pd

DATA = os.path.join("data", "cairo_air_2025_hourly.csv")
OUT = "outputs"

# In Egypt the working week runs Sunday to Thursday; Friday and Saturday are the weekend.
WEEKEND_DAYS = (4, 5)  # pandas: Monday=0 ... Sunday=6, so 4=Friday, 5=Saturday

# World Health Organization 24-hour guideline for PM2.5.
WHO_PM25_24H = 15.0


def load_hours():
    """Read the hourly CSV and add the columns the analysis needs."""
    hours = pd.read_csv(DATA, parse_dates=["time"])
    hours["hour"] = hours["time"].dt.hour
    hours["date"] = hours["time"].dt.date
    hours["month"] = hours["time"].dt.month
    hours["day_of_week"] = hours["time"].dt.dayofweek
    hours["day_type"] = "Working day"
    hours.loc[hours["day_of_week"].isin(WEEKEND_DAYS), "day_type"] = "Weekend"
    return hours


def hourly_profile(hours):
    """Average of each pollutant for every hour of the day, split by day type."""
    profile = (
        hours.groupby(["day_type", "hour"])[["nitrogen_dioxide", "pm2_5", "pm10", "ozone"]]
        .mean()
        .reset_index()
    )
    return profile


def monthly_summary(hours):
    """Average PM2.5 and NO2 per month, plus how many days broke the WHO guideline."""
    daily = (
        hours.groupby("date")[["pm2_5", "nitrogen_dioxide"]]
        .mean()
        .reset_index()
    )
    daily["month"] = pd.to_datetime(daily["date"]).dt.month

    monthly = daily.groupby("month")[["pm2_5", "nitrogen_dioxide"]].mean().reset_index()
    days_over = (
        daily.assign(over=daily["pm2_5"] > WHO_PM25_24H)
        .groupby("month")["over"]
        .sum()
        .reset_index()
        .rename(columns={"over": "days_over_who_guideline"})
    )
    return monthly.merge(days_over, on="month"), daily


def main():
    os.makedirs(OUT, exist_ok=True)
    hours = load_hours()
    profile = hourly_profile(hours)
    monthly, daily = monthly_summary(hours)

    profile.to_csv(os.path.join(OUT, "hourly_profile.csv"), index=False)
    monthly.to_csv(os.path.join(OUT, "monthly_summary.csv"), index=False)

    working = profile[profile["day_type"] == "Working day"].set_index("hour")
    weekend = profile[profile["day_type"] == "Weekend"].set_index("hour")

    working_peak_hour = int(working["nitrogen_dioxide"].idxmax())
    weekend_peak_hour = int(weekend["nitrogen_dioxide"].idxmax())
    working_peak = working["nitrogen_dioxide"].max()
    weekend_peak = weekend["nitrogen_dioxide"].max()
    night = working.loc[[2, 3, 4], "nitrogen_dioxide"].mean()

    pm25_mean = hours["pm2_5"].mean()
    no2_mean = hours["nitrogen_dioxide"].mean()
    correlation = daily["nitrogen_dioxide"].corr(daily["pm2_5"])
    days_over = int((daily["pm2_5"] > WHO_PM25_24H).sum())
    worst_month = monthly.loc[monthly["pm2_5"].idxmax()]

    summary = f"""# Cairo air quality, 2025

Hours of data: {len(hours)} (one full year, hour by hour)
Average PM2.5: {pm25_mean:.1f} ug/m3
Average NO2: {no2_mean:.1f} ug/m3

## The traffic clock

- NO2 peaks at {working_peak_hour}:00 on working days, at {working_peak:.1f} ug/m3
- NO2 peaks at {weekend_peak_hour}:00 at the weekend, at {weekend_peak:.1f} ug/m3
- The quietest hours (02:00-04:00) average {night:.1f} ug/m3 on working days
- Peak / night ratio on working days: {working_peak / night:.1f}x

## Fine dust

- Days whose average PM2.5 was above the WHO 24-hour guideline of {WHO_PM25_24H:.0f} ug/m3: {days_over} of {len(daily)}
- Worst month: {int(worst_month['month'])} with {worst_month['pm2_5']:.1f} ug/m3 average
- Correlation between daily NO2 and daily PM2.5: {correlation:.2f}
"""
    with open(os.path.join(OUT, "summary.md"), "w", encoding="utf-8") as handle:
        handle.write(summary)
    print(summary)

    # Chart 1: NO2 through the day, working day vs weekend.
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.plot(working.index, working["nitrogen_dioxide"], marker="o", markersize=3,
            color="#0f766e", label="Working day (Sun-Thu)")
    ax.plot(weekend.index, weekend["nitrogen_dioxide"], marker="o", markersize=3,
            color="#b45309", label="Weekend (Fri-Sat)")
    ax.set_title("NO2 through the day in Cairo, 2025")
    ax.set_xlabel("Hour of day")
    ax.set_ylabel("NO2 (ug/m3)")
    ax.set_xticks(range(0, 24, 3))
    ax.grid(alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "no2_by_hour.png"), dpi=150)
    plt.close(fig)

    # Chart 2: PM2.5 by month, with the WHO guideline as a reference line.
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.bar(monthly["month"], monthly["pm2_5"], color="#0f766e")
    ax.axhline(WHO_PM25_24H, color="#b91c1c", linestyle="--", linewidth=1,
               label=f"WHO 24-hour guideline ({WHO_PM25_24H:.0f})")
    ax.set_title("Average PM2.5 by month, Cairo 2025")
    ax.set_xlabel("Month")
    ax.set_ylabel("PM2.5 (ug/m3)")
    ax.set_xticks(range(1, 13))
    ax.grid(axis="y", alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "pm25_by_month.png"), dpi=150)
    plt.close(fig)

    # Chart 3: do dusty days also have more NO2? One dot per day.
    fig, ax = plt.subplots(figsize=(6, 5))
    ax.scatter(daily["nitrogen_dioxide"], daily["pm2_5"], s=14, alpha=0.6, color="#0f766e")
    ax.set_title(f"Daily NO2 vs daily PM2.5 (correlation {correlation:.2f})")
    ax.set_xlabel("NO2 (ug/m3)")
    ax.set_ylabel("PM2.5 (ug/m3)")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "no2_vs_pm25.png"), dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()

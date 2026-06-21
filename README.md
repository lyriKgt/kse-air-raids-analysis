# Time Series Analysis of Air Raid Alerts in Ukraine

Project for the **KSE Agentic AI Summer School — Stage 2**.

Exploratory time-series analysis of the [Ukrainian air raid sirens dataset](https://github.com/Vadimkin/ukrainian-air-raid-sirens-dataset)
(~271k official alerts, March 2022 → June 2026). Built with `pandas` + `matplotlib`.

## What it does

`analysis.py`:

1. **Loads & cleans** the CSV — parses UTC timestamps, drops rows without a start
   time, converts to Kyiv local time, derives alert duration, and tidies oblast names.
2. Produces four charts (saved to `charts/`):

| Chart | Description |
|-------|-------------|
| `01_alerts_by_month.png` | Monthly alert count — the core time series, with a 3-month rolling-average trend line |
| `02_top_regions.png` | Top-5 regions (oblasts) by number of alerts |
| `03_alerts_by_hour.png` | Distribution of alerts by hour of day (Kyiv time) |
| `04_alerts_by_weekday.png` | Distribution of alerts by day of week |

## Key findings

- **Strong upward trend** — alerts climbed from ~3–4k/month in 2022–2024 to a peak of
  **>16k/month in late 2025 / early 2026**, clearly visible in the rolling average.
- **Most-targeted regions:** Dnipropetrovska, Kharkivska, Donetska, Zaporizka, Sumska —
  frontline and border oblasts dominate.
- **Time of day:** alerts peak in the **evening (around 21:00 Kyiv time)**.
- **Median alert duration:** ~49 minutes.

## How to run

```bash
pip install -r requirements.txt
python3 analysis.py
```

The script fetches the dataset directly from GitHub (or uses a local `data.csv` if
present) and writes all charts to `charts/`.

## Stack

- Python 3
- pandas
- matplotlib

## Data source

[Vadimkin/ukrainian-air-raid-sirens-dataset](https://github.com/Vadimkin/ukrainian-air-raid-sirens-dataset)
— `datasets/official_data_en.csv`.

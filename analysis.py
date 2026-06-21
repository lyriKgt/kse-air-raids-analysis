"""
Time Series Analysis of Air Raid Alerts in Ukraine
KSE Agentic AI Summer School — Stage 2

Dataset: Ukrainian air raid sirens dataset (Vadimkin)
https://github.com/Vadimkin/ukrainian-air-raid-sirens-dataset

Stack: pandas + matplotlib
Outputs: PNG charts in ./charts/
"""

import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # headless rendering on the server
import matplotlib.pyplot as plt

DATA_URL = (
    "https://raw.githubusercontent.com/Vadimkin/"
    "ukrainian-air-raid-sirens-dataset/main/datasets/official_data_en.csv"
)
CHARTS_DIR = "charts"


def load_and_clean() -> pd.DataFrame:
    """Load the CSV and do basic cleaning."""
    # Prefer a local copy if present (offline runs), otherwise fetch from GitHub.
    src = "data.csv" if os.path.exists("data.csv") else DATA_URL
    df = pd.read_csv(src)

    # Parse timestamps (UTC, tz-aware in the source).
    df["started_at"] = pd.to_datetime(df["started_at"], utc=True, errors="coerce")
    df["finished_at"] = pd.to_datetime(df["finished_at"], utc=True, errors="coerce")

    # Drop rows without a start time — they are useless for a time series.
    df = df.dropna(subset=["started_at"]).copy()

    # Convert to Kyiv local time so "hour of day" is meaningful.
    df["started_local"] = df["started_at"].dt.tz_convert("Europe/Kyiv")

    # Alert duration in minutes (handy derived feature).
    df["duration_min"] = (
        df["finished_at"] - df["started_at"]
    ).dt.total_seconds() / 60.0

    # Clean oblast names: trim and drop the " oblast" suffix for readability.
    df["oblast"] = (
        df["oblast"].astype(str).str.replace(" oblast", "", regex=False).str.strip()
    )

    print(f"Loaded {len(df):,} alerts")
    print(f"Period: {df['started_at'].min()}  ->  {df['started_at'].max()}")
    return df


def plot_monthly(df: pd.DataFrame) -> None:
    """1. Alerts per month — the core time series, with a 3-month rolling mean."""
    monthly = (
        df.set_index("started_local")
        .resample("ME")
        .size()
        .rename("alerts")
    )
    rolling = monthly.rolling(3, min_periods=1).mean()

    fig, ax = plt.subplots(figsize=(13, 6))
    ax.plot(monthly.index, monthly.values, marker="o", lw=1.5,
            color="#c0392b", label="Alerts per month")
    ax.plot(rolling.index, rolling.values, lw=2.5, ls="--",
            color="#2c3e50", label="3-month rolling average (trend)")
    ax.set_title("Air Raid Alerts in Ukraine — Monthly Time Series", fontsize=14, fontweight="bold")
    ax.set_xlabel("Month")
    ax.set_ylabel("Number of alerts")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(f"{CHARTS_DIR}/01_alerts_by_month.png", dpi=120)
    plt.close(fig)


def plot_top_regions(df: pd.DataFrame, n: int = 5) -> None:
    """2. Top-N oblasts by alert count."""
    top = df["oblast"].value_counts().head(n)

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh(top.index[::-1], top.values[::-1], color="#e67e22")
    ax.set_title(f"Top {n} Regions by Number of Air Raid Alerts", fontsize=14, fontweight="bold")
    ax.set_xlabel("Number of alerts")
    for i, v in enumerate(top.values[::-1]):
        ax.text(v, i, f" {v:,}", va="center", fontsize=10)
    ax.grid(alpha=0.3, axis="x")
    fig.tight_layout()
    fig.savefig(f"{CHARTS_DIR}/02_top_regions.png", dpi=120)
    plt.close(fig)


def plot_by_hour(df: pd.DataFrame) -> None:
    """3. Alerts by hour of day (Kyiv local time)."""
    by_hour = df["started_local"].dt.hour.value_counts().sort_index()

    fig, ax = plt.subplots(figsize=(12, 6))
    ax.bar(by_hour.index, by_hour.values, color="#2980b9")
    ax.set_title("Air Raid Alerts by Hour of Day (Kyiv time)", fontsize=14, fontweight="bold")
    ax.set_xlabel("Hour of day")
    ax.set_ylabel("Number of alerts")
    ax.set_xticks(range(0, 24))
    ax.grid(alpha=0.3, axis="y")
    fig.tight_layout()
    fig.savefig(f"{CHARTS_DIR}/03_alerts_by_hour.png", dpi=120)
    plt.close(fig)


def plot_weekday(df: pd.DataFrame) -> None:
    """4. (Bonus) Alerts by day of week."""
    order = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    by_dow = df["started_local"].dt.dayofweek.value_counts().sort_index()
    by_dow.index = [order[i] for i in by_dow.index]

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.bar(by_dow.index, by_dow.values, color="#16a085")
    ax.set_title("Air Raid Alerts by Day of Week", fontsize=14, fontweight="bold")
    ax.set_xlabel("Day of week")
    ax.set_ylabel("Number of alerts")
    ax.grid(alpha=0.3, axis="y")
    fig.tight_layout()
    fig.savefig(f"{CHARTS_DIR}/04_alerts_by_weekday.png", dpi=120)
    plt.close(fig)


def main() -> None:
    os.makedirs(CHARTS_DIR, exist_ok=True)
    df = load_and_clean()

    plot_monthly(df)
    plot_top_regions(df)
    plot_by_hour(df)
    plot_weekday(df)

    # Quick textual summary printed to console.
    print("\n=== Summary ===")
    print("Top 5 regions:")
    print(df["oblast"].value_counts().head(5).to_string())
    print(f"\nMedian alert duration: {df['duration_min'].median():.1f} min")
    print(f"Busiest hour (Kyiv): {df['started_local'].dt.hour.value_counts().idxmax()}:00")
    print("\nCharts saved to ./charts/")


if __name__ == "__main__":
    main()

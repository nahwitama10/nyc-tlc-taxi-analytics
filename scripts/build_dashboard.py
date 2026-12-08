"""Generate static publication-grade PNG charts and an interactive Plotly HTML dashboard."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
DASHBOARD_DIR = PROJECT_ROOT / "dashboard"
CHARTS_DIR = DASHBOARD_DIR / "charts"

PALETTE = {
    "navy": "#0F172A",
    "slate": "#64748B",
    "light_slate": "#94A3B8",
    "blue": "#2563EB",
    "amber": "#F59E0B",
    "gold": "#D97706",
    "emerald": "#059669",
    "rose": "#E11D48",
    "bg": "#FFFFFF",
    "grid": "#E2E8F0",
}

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "text.parse_math": False,
        "axes.edgecolor": "#CBD5E1",
        "axes.linewidth": 0.8,
        "axes.grid": True,
        "grid.color": PALETTE["grid"],
        "grid.linestyle": "--",
        "grid.linewidth": 0.6,
        "figure.facecolor": PALETTE["bg"],
        "axes.facecolor": PALETTE["bg"],
    }
)


def load_data() -> tuple[dict, dict[str, pd.DataFrame]]:
    """Load executive summary JSON and all processed CSV outputs."""
    summary = json.loads((PROCESSED_DIR / "executive_summary.json").read_text(encoding="utf-8"))
    frames = {
        "audit": pd.read_csv(PROCESSED_DIR / "data_quality_audit.csv"),
        "period": pd.read_csv(PROCESSED_DIR / "kpi_period_summary.csv"),
        "monthly": pd.read_csv(PROCESSED_DIR / "kpi_monthly_trends.csv"),
        "daily": pd.read_csv(PROCESSED_DIR / "kpi_daily_congestion_trend.csv"),
        "demand": pd.read_csv(PROCESSED_DIR / "demand_hour_dow.csv"),
        "payment": pd.read_csv(PROCESSED_DIR / "payment_and_tip_economics.csv"),
        "fare_tip": pd.read_csv(PROCESSED_DIR / "fare_bucket_tipping.csv"),
        "zones": pd.read_csv(PROCESSED_DIR / "top_pickup_zones.csv"),
        "corridors": pd.read_csv(PROCESSED_DIR / "top_corridors.csv"),
        "airport": pd.read_csv(PROCESSED_DIR / "airport_vs_city.csv"),
    }
    return summary, frames


def chart_01_monthly_yoy(monthly: pd.DataFrame) -> None:
    """Plot Q1 2024 vs. Q1 2025 Monthly Trips and Gross Revenue with YoY labels."""
    m24 = monthly[monthly["pickup_year"] == 2024].sort_values("month_num")
    m25 = monthly[monthly["pickup_year"] == 2025].sort_values("month_num")
    labels = ["January", "February", "March"]
    x = np.arange(len(labels))
    width = 0.36

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.4), dpi=180)
    fig.subplots_adjust(wspace=0.24, top=0.80, bottom=0.14, left=0.07, right=0.97)

    # Panel 1: Monthly Trips (Millions)
    t24 = m24["total_trips"].values / 1e6
    t25 = m25["total_trips"].values / 1e6
    b1 = ax1.bar(x - width / 2, t24, width, label="Q1 2024", color=PALETTE["light_slate"], zorder=3)
    b2 = ax1.bar(x + width / 2, t25, width, label="Q1 2025", color=PALETTE["amber"], zorder=3)

    for rect, val in zip(b1, t24):
        ax1.text(rect.get_x() + rect.get_width() / 2, val + 0.08, f"{val:.2f}M", ha="center", va="bottom", fontsize=9, color="#334155")
    for rect, val, yoy in zip(b2, t25, m25["yoy_trips_pct"].values):
        ax1.text(rect.get_x() + rect.get_width() / 2, val + 0.08, f"{val:.2f}M\n(+{yoy:.1f}%)", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=PALETTE["navy"])

    ax1.set_title("Monthly Clean Trip Volume (Millions)", fontsize=12, fontweight="bold", pad=12, color=PALETTE["navy"])
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels, fontsize=10.5)
    ax1.set_ylabel("Trips (Millions)", fontsize=10)
    ax1.set_ylim(0, max(t25) * 1.24)
    ax1.yaxis.set_major_formatter(mtick.FormatStrFormatter("%.1fM"))
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(frameon=False, loc="upper left")

    # Panel 2: Monthly Gross Revenue ($M)
    r24 = m24["gross_revenue"].values / 1e6
    r25 = m25["gross_revenue"].values / 1e6
    b3 = ax2.bar(x - width / 2, r24, width, label="Q1 2024", color=PALETTE["light_slate"], zorder=3)
    b4 = ax2.bar(x + width / 2, r25, width, label="Q1 2025", color=PALETTE["blue"], zorder=3)

    for rect, val in zip(b3, r24):
        ax2.text(rect.get_x() + rect.get_width() / 2, val + 2.0, f"${val:.1f}M", ha="center", va="bottom", fontsize=9, color="#334155")
    for rect, val, yoy in zip(b4, r25, m25["yoy_revenue_pct"].values):
        ax2.text(rect.get_x() + rect.get_width() / 2, val + 2.0, f"${val:.1f}M\n(+{yoy:.1f}%)", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=PALETTE["navy"])

    ax2.set_title("Monthly Gross Revenue ($ Millions)", fontsize=12, fontweight="bold", pad=12, color=PALETTE["navy"])
    ax2.set_xticks(x)
    ax2.set_xticklabels(labels, fontsize=10.5)
    ax2.set_ylabel("Gross Revenue ($M)", fontsize=10)
    ax2.set_ylim(0, max(r25) * 1.24)
    ax2.yaxis.set_major_formatter(mtick.FormatStrFormatter("$%.0fM"))
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(frameon=False, loc="upper left")

    fig.suptitle("NYC Yellow Taxi Q1 YoY Growth: Demand & Revenue Rebounded Across Every Month", fontsize=14, fontweight="bold", color=PALETTE["navy"], y=0.95)
    fig.savefig(CHARTS_DIR / "01_monthly_yoy_performance.png", dpi=180)
    plt.close(fig)


def chart_02_daily_congestion(daily: pd.DataFrame, summary: dict) -> None:
    """Plot Daily Trips (7-day MA) YoY and Q1 2025 Daily CBD Congestion Fee collected."""
    df = daily.copy()
    # Align both years onto a synthetic 2025 calendar axis (skipping Feb 29 leap day for YoY alignment)
    df = df[df["month_day"] != "02-29"].copy()
    df["aligned_date"] = pd.to_datetime("2025-" + df["month_day"])

    d24 = df[df["pickup_year"] == 2024].sort_values("aligned_date").copy()
    d25 = df[df["pickup_year"] == 2025].sort_values("aligned_date").copy()
    d24["trips_ma7"] = d24["total_trips"].rolling(7, min_periods=1).mean() / 1e3
    d25["trips_ma7"] = d25["total_trips"].rolling(7, min_periods=1).mean() / 1e3

    launch_dt = pd.Timestamp("2025-01-05")
    cbd_total_m = summary["q1_2025"]["total_cbd_fee"] / 1e6
    cbd_share = summary["post_jan5_2025_cbd"]["post_launch_cbd_share_pct"]

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(13.5, 7.2), dpi=180, sharex=True, gridspec_kw={"height_ratios": [1.3, 1.0]})
    fig.subplots_adjust(hspace=0.18, top=0.86, bottom=0.10, left=0.08, right=0.96)

    # Top panel: 7-day rolling trips
    ax1.plot(d24["aligned_date"], d24["trips_ma7"], color=PALETTE["slate"], linestyle="--", linewidth=2.0, label="Q1 2024 (7-Day Avg)")
    ax1.plot(d25["aligned_date"], d25["trips_ma7"], color=PALETTE["blue"], linewidth=2.5, label="Q1 2025 (7-Day Avg)")
    ax1.fill_between(d25["aligned_date"], d24["trips_ma7"].values, d25["trips_ma7"].values, color=PALETTE["blue"], alpha=0.09)
    ax1.axvline(launch_dt, color=PALETTE["rose"], linestyle=":", linewidth=1.8)
    ax1.annotate(
        "Jan 5, 2025:\nCBD Congestion Pricing Launch",
        xy=(launch_dt, d25.loc[d25["aligned_date"] == launch_dt, "trips_ma7"].iloc[0]),
        xytext=(pd.Timestamp("2025-01-12"), 129),
        arrowprops={"arrowstyle": "->", "color": PALETTE["rose"], "lw": 1.3},
        fontsize=9.5,
        fontweight="bold",
        color=PALETTE["rose"],
        bbox={"boxstyle": "round,pad=0.3", "facecolor": "#FFF1F2", "edgecolor": PALETTE["rose"], "lw": 0.8},
    )
    ax1.set_ylabel("Daily Trips (Thousands)", fontsize=10)
    ax1.set_title("7-Day Rolling Daily Trip Volume (Q1 2024 vs. Q1 2025)", fontsize=11.5, fontweight="bold", color=PALETTE["navy"], loc="left")
    ax1.set_ylim(75, 142)
    ax1.yaxis.set_major_formatter(mtick.FormatStrFormatter("%.0fK"))
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(frameon=False, loc="lower right")

    # Bottom panel: Daily CBD Congestion Fee Revenue ($K)
    ax2.bar(d25["aligned_date"], d25["total_cbd_fee"] / 1e3, color=PALETTE["amber"], width=0.8, alpha=0.9, label="Daily CBD Fee Collected ($K)")
    ax2.axvline(launch_dt, color=PALETTE["rose"], linestyle=":", linewidth=1.8)
    ax2.text(
        pd.Timestamp("2025-01-08"),
        95,
        f"Q1 2025 Total CBD Fee: ${cbd_total_m:.2f}M  |  {cbd_share:.1f}% of post-launch trips incurred the fee",
        fontsize=9.5,
        fontweight="bold",
        color=PALETTE["navy"],
        bbox={"boxstyle": "round,pad=0.35", "facecolor": "#FEF3C7", "edgecolor": PALETTE["amber"], "lw": 0.8},
    )
    ax2.set_ylabel("CBD Fee ($ Thousands)", fontsize=10)
    ax2.set_title("Daily CBD Congestion Fee Collected (Q1 2025)", fontsize=11.5, fontweight="bold", color=PALETTE["navy"], loc="left")
    ax2.set_ylim(0, 110)
    ax2.yaxis.set_major_formatter(mtick.FormatStrFormatter("$%.0fK"))
    ax2.xaxis.set_major_locator(mdates.DayLocator(bymonthday=[1, 15]))
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.suptitle("Congestion Pricing Impact: Trip Volume Remained +12.8% YoY While Raising $5.57M in CBD Fees", fontsize=14, fontweight="bold", color=PALETTE["navy"], y=0.95)
    fig.savefig(CHARTS_DIR / "02_daily_congestion_impact.png", dpi=180)
    plt.close(fig)


def chart_03_demand_heatmap(demand: pd.DataFrame, summary: dict) -> None:
    """Plot Day-of-Week x Hour-of-Day Trip Demand Heatmap for Q1 2025."""
    d25 = demand[demand["period"] == "Q1 2025"].copy()
    pivot = d25.pivot(index="pickup_dow_num", columns="pickup_hour", values="total_trips") / 1e3
    dow_labels = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

    fig, ax = plt.subplots(figsize=(13.5, 5.2), dpi=180)
    fig.subplots_adjust(top=0.82, bottom=0.14, left=0.07, right=0.96)

    im = ax.imshow(pivot.values, aspect="auto", cmap="YlOrRd")
    cbar = fig.colorbar(im, ax=ax, pad=0.02)
    cbar.set_label("Total Q1 2025 Trips (Thousands)", fontsize=9.5)

    ax.set_yticks(np.arange(len(dow_labels)))
    ax.set_yticklabels(dow_labels, fontsize=10.5, fontweight="bold")
    ax.set_xticks(np.arange(24))
    ax.set_xticklabels([f"{h:02d}:00" for h in range(24)], rotation=45, ha="right", fontsize=8.5)
    ax.set_xlabel("Pickup Hour of Day", fontsize=10.5)
    ax.grid(False)

    # Highlight peak slot
    peak_dow_name = summary["peak_demand_slot_2025"]["pickup_dow_name"]
    peak_hour = int(summary["peak_demand_slot_2025"]["pickup_hour"])
    peak_trips = summary["peak_demand_slot_2025"]["total_trips"] / 1e3
    peak_speed = summary["peak_demand_slot_2025"]["avg_speed_mph"]
    row_idx = dow_labels.index(peak_dow_name)

    ax.add_patch(plt.Rectangle((peak_hour - 0.5, row_idx - 0.5), 1, 1, fill=False, edgecolor=PALETTE["navy"], linewidth=2.2))
    ax.annotate(
        f"Peak: {peak_dow_name} {peak_hour:02d}:00\n{peak_trips:.1f}K trips ({peak_speed:.1f} mph)",
        xy=(peak_hour, row_idx),
        xytext=(max(peak_hour - 5.5, 1), row_idx - 1.6),
        arrowprops={"arrowstyle": "->", "color": PALETTE["navy"], "lw": 1.3},
        fontsize=9,
        fontweight="bold",
        color=PALETTE["navy"],
        bbox={"boxstyle": "round,pad=0.3", "facecolor": "#FFFFFF", "edgecolor": PALETTE["navy"], "alpha": 0.95},
    )

    fig.suptitle("Q1 2025 Temporal Demand Heatmap: Weekday Evening Commutes & Weekend Late-Night Peaks", fontsize=13.5, fontweight="bold", color=PALETTE["navy"], y=0.94)
    ax.set_title("Aggregate Q1 2025 trips by Day of Week and Pickup Hour (thousands)", fontsize=10, color=PALETTE["slate"], pad=10)
    fig.savefig(CHARTS_DIR / "03_demand_heatmap.png", dpi=180)
    plt.close(fig)


def chart_04_zones_and_airports(zones: pd.DataFrame, airport: pd.DataFrame) -> None:
    """Plot Top 10 Pickup Zones by Q1 2025 Revenue and Airport vs. City comparison."""
    top10 = zones.sort_values("revenue_rank_2025").head(10).iloc[::-1]
    a25 = airport[airport["period"] == "Q1 2025"].copy()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.0, 5.8), dpi=180, gridspec_kw={"width_ratios": [1.55, 1.0]})
    fig.subplots_adjust(wspace=0.30, top=0.82, bottom=0.13, left=0.22, right=0.96)

    # Panel 1: Top 10 Pickup Zones
    colors = [PALETTE["blue"] if b == "Queens" else PALETTE["amber"] for b in top10["pu_borough"]]
    revs = top10["revenue_2025"].values / 1e6
    y_pos = np.arange(len(top10))
    bars = ax1.barh(y_pos, revs, color=colors, height=0.66, zorder=3)

    for bar, rev, yoy in zip(bars, revs, top10["yoy_revenue_pct"].values):
        sign = "+" if yoy >= 0 else ""
        color_txt = PALETTE["emerald"] if yoy >= 0 else PALETTE["rose"]
        ax1.text(rev + 0.4, bar.get_y() + bar.get_height() / 2, f"${rev:.1f}M ({sign}{yoy:.1f}%)", va="center", ha="left", fontsize=8.8, fontweight="bold", color=color_txt)

    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(top10["pu_zone"], fontsize=9.5)
    ax1.set_xlabel("Q1 2025 Gross Revenue ($M)", fontsize=10)
    ax1.set_xlim(0, max(revs) * 1.32)
    ax1.xaxis.set_major_formatter(mtick.FormatStrFormatter("$%.0fM"))
    ax1.set_title("Top 10 Pickup Zones by Revenue (with YoY %)", fontsize=11.5, fontweight="bold", color=PALETTE["navy"], pad=10)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Custom legend for Borough color
    from matplotlib.patches import Patch
    ax1.legend(
        handles=[Patch(facecolor=PALETTE["blue"], label="Queens (Airports)"), Patch(facecolor=PALETTE["amber"], label="Manhattan CBD / UES")],
        frameon=False,
        loc="lower right",
        fontsize=9,
    )

    # Panel 2: Airport vs. City Share of Trips vs. Share of Revenue (Q1 2025)
    seg_order = ["Airport Trips", "City Trips"]
    a25 = a25.set_index("trip_segment").loc[seg_order].reset_index()
    x = np.arange(2)
    w = 0.34
    b_t = ax2.bar(x - w / 2, a25["trip_share_pct"], w, label="% of Total Trips", color=PALETTE["light_slate"], zorder=3)
    b_r = ax2.bar(x + w / 2, a25["revenue_share_pct"], w, label="% of Gross Revenue", color=PALETTE["navy"], zorder=3)

    for rect, val in zip(b_t, a25["trip_share_pct"]):
        ax2.text(rect.get_x() + rect.get_width() / 2, val + 1.5, f"{val:.1f}%", ha="center", va="bottom", fontsize=9.5, color="#334155")
    for rect, val, avg_tot in zip(b_r, a25["revenue_share_pct"], a25["avg_total_amount"]):
        ax2.text(rect.get_x() + rect.get_width() / 2, val + 1.5, f"{val:.1f}%\n(${avg_tot:.2f}/trip)", ha="center", va="bottom", fontsize=8.8, fontweight="bold", color=PALETTE["navy"])

    ax2.set_xticks(x)
    ax2.set_xticklabels(["Airport Trips", "City Trips"], fontsize=10.5, fontweight="bold")
    ax2.set_ylabel("Share of Q1 2025 Total (%)", fontsize=10)
    ax2.set_ylim(0, 108)
    ax2.yaxis.set_major_formatter(mtick.FormatStrFormatter("%.0f%%"))
    ax2.set_title("Q1 2025 Segment Economics: Airport vs. City", fontsize=11.5, fontweight="bold", color=PALETTE["navy"], pad=10)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(frameon=False, loc="upper left", fontsize=9)

    fig.suptitle("Zone & Segment Economics: Airports Drive 24% of Revenue From 8.3% of Trips While Midtown Surges", fontsize=13.5, fontweight="bold", color=PALETTE["navy"], y=0.94)
    fig.savefig(CHARTS_DIR / "04_top_zones_corridors.png", dpi=180)
    plt.close(fig)


def chart_05_tipping_and_payment(payment: pd.DataFrame, fare_tip: pd.DataFrame) -> None:
    """Plot Payment Method Mix YoY and Credit Card Tip % across Fare Tiers."""
    order = ["Credit Card", "Flex Fare / App", "Cash", "Dispute", "No Charge"]
    p24 = payment[payment["period"] == "Q1 2024"].set_index("payment_label").reindex(order).fillna(0)
    p25 = payment[payment["period"] == "Q1 2025"].set_index("payment_label").reindex(order).fillna(0)

    ft25 = fare_tip[fare_tip["period"] == "Q1 2025"].sort_values("fare_bucket")
    ft_labels = [lbl.split(". ", 1)[1] for lbl in ft25["fare_bucket"]]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.8, 5.4), dpi=180)
    fig.subplots_adjust(wspace=0.25, top=0.80, bottom=0.16, left=0.07, right=0.96)

    # Panel 1: Payment Share YoY
    x = np.arange(len(order))
    w = 0.36
    b24 = ax1.bar(x - w / 2, p24["trip_share_pct"], w, label="Q1 2024", color=PALETTE["light_slate"], zorder=3)
    b25 = ax1.bar(x + w / 2, p25["trip_share_pct"], w, label="Q1 2025", color=PALETTE["blue"], zorder=3)

    for rect, val in zip(b24, p24["trip_share_pct"]):
        ax1.text(rect.get_x() + rect.get_width() / 2, val + 1.0, f"{val:.1f}%", ha="center", va="bottom", fontsize=8.5, color="#334155")
    for rect, val in zip(b25, p25["trip_share_pct"]):
        ax1.text(rect.get_x() + rect.get_width() / 2, val + 1.0, f"{val:.1f}%", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=PALETTE["navy"])

    ax1.set_xticks(x)
    ax1.set_xticklabels(order, rotation=15, ha="right", fontsize=9.5)
    ax1.set_ylabel("Share of Trips (%)", fontsize=10)
    ax1.set_ylim(0, 90)
    ax1.yaxis.set_major_formatter(mtick.FormatStrFormatter("%.0f%%"))
    ax1.set_title("Payment Method Mix: Flex Fare / App Surged +10.2 pp", fontsize=11.5, fontweight="bold", color=PALETTE["navy"], pad=10)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(frameon=False, loc="upper right")

    # Panel 2: Credit Card Tip % by Fare Tier (Q1 2025)
    x2 = np.arange(len(ft_labels))
    w2 = 0.38
    b_avg = ax2.bar(x2 - w2 / 2, ft25["avg_tip_pct"], w2, label="Mean Tip % (of Base Fare)", color=PALETTE["amber"], zorder=3)
    b_med = ax2.bar(x2 + w2 / 2, ft25["median_tip_pct"], w2, label="Median Tip % (of Base Fare)", color=PALETTE["emerald"], zorder=3)

    for rect, val in zip(b_avg, ft25["avg_tip_pct"]):
        ax2.text(rect.get_x() + rect.get_width() / 2, val + 0.6, f"{val:.1f}%", ha="center", va="bottom", fontsize=8.0, fontweight="bold", color=PALETTE["navy"])
    for rect, val in zip(b_med, ft25["median_tip_pct"]):
        ax2.text(rect.get_x() + rect.get_width() / 2, val + 0.6, f"{val:.1f}%", ha="center", va="bottom", fontsize=8.0, color="#065F46")

    ax2.set_xticks(x2)
    ax2.set_xticklabels(ft_labels, rotation=15, ha="right", fontsize=9.5)
    ax2.set_ylabel("Credit Card Tip % of Base Fare", fontsize=10)
    ax2.set_ylim(0, 39)
    ax2.yaxis.set_major_formatter(mtick.FormatStrFormatter("%.0f%%"))
    ax2.set_title("Q1 2025 Credit Card Tip Rate by Fare Tier", fontsize=11.5, fontweight="bold", color=PALETTE["navy"], pad=10)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(frameon=False, loc="upper right")

    fig.suptitle("Payment & Tipping Economics: App-Based Flex Fares Expand While Short Rides Yield Higher Tip %", fontsize=13.5, fontweight="bold", color=PALETTE["navy"], y=0.94)
    fig.savefig(CHARTS_DIR / "05_tipping_and_payment_economics.png", dpi=180)
    plt.close(fig)


def build_interactive_html(summary: dict, frames: dict[str, pd.DataFrame]) -> None:
    """Build a self-contained interactive Plotly.js executive dashboard HTML page."""
    def clean_records(df: pd.DataFrame) -> list[dict]:
        return df.astype(object).where(pd.notnull(df), None).to_dict(orient="records")

    payload = {
        "summary": summary,
        "audit": clean_records(frames["audit"])[0],
        "period": clean_records(frames["period"]),
        "monthly": clean_records(frames["monthly"]),
        "daily": clean_records(frames["daily"]),
        "demand": clean_records(frames["demand"]),
        "payment": clean_records(frames["payment"]),
        "fare_tip": clean_records(frames["fare_tip"]),
        "zones": clean_records(frames["zones"]),
        "corridors": clean_records(frames["corridors"]),
        "airport": clean_records(frames["airport"]),
    }
    data_json = json.dumps(payload, allow_nan=False)

    html_template = """<!DOCTYPE html>
<html lang="en" data-theme="light">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>NYC Yellow Taxi Analytics | Q1 2024 vs. Q1 2025</title>
  <script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
  <style>
    :root {
      --bg: #f1f5f9;
      --surface: #ffffff;
      --surface-alt: #f8fafc;
      --navy: #0f172a;
      --text: #0f172a;
      --slate: #475569;
      --muted: #64748b;
      --border: #e2e8f0;
      --amber: #f59e0b;
      --amber-soft: rgba(245, 158, 11, 0.12);
      --blue: #2563eb;
      --blue-soft: rgba(37, 99, 235, 0.10);
      --green: #059669;
      --red: #e11d48;
      --shadow: 0 2px 8px rgba(15, 23, 42, 0.05);
      --shadow-hover: 0 12px 28px rgba(15, 23, 42, 0.11);
      --th-bg: #f1f5f9;
    }
    html[data-theme="dark"] {
      --bg: #0b1120;
      --surface: #111827;
      --surface-alt: #1e293b;
      --navy: #f8fafc;
      --text: #f1f5f9;
      --slate: #cbd5e1;
      --muted: #94a3b8;
      --border: #1f2937;
      --amber: #fbbf24;
      --amber-soft: rgba(251, 191, 36, 0.14);
      --blue: #60a5fa;
      --blue-soft: rgba(96, 165, 250, 0.14);
      --green: #34d399;
      --red: #fb7185;
      --shadow: 0 2px 10px rgba(0, 0, 0, 0.35);
      --shadow-hover: 0 14px 32px rgba(0, 0, 0, 0.55);
      --th-bg: #1e293b;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    html { scroll-behavior: smooth; }
    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.5;
      transition: background 0.3s ease, color 0.3s ease;
    }
    @keyframes fadeSlideUp {
      from { opacity: 0; transform: translateY(14px); }
      to { opacity: 1; transform: translateY(0); }
    }
    @keyframes pulseRing {
      0% { box-shadow: 0 0 0 0 rgba(245, 158, 11, 0.55); }
      70% { box-shadow: 0 0 0 10px rgba(245, 158, 11, 0); }
      100% { box-shadow: 0 0 0 0 rgba(245, 158, 11, 0); }
    }
    @keyframes rippleOut {
      to { transform: scale(3.5); opacity: 0; }
    }
    header {
      background: linear-gradient(135deg, #0f172a 0%, #1e293b 65%, #0f172a 100%);
      color: #fff;
      padding: 26px 28px 22px;
      border-bottom: 4px solid #f59e0b;
      position: relative;
      overflow: hidden;
    }
    .header-inner {
      max-width: 1340px;
      margin: 0 auto;
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: flex-end;
      gap: 16px;
    }
    .eyebrow {
      text-transform: uppercase;
      letter-spacing: 0.08em;
      font-size: 12px;
      font-weight: 700;
      color: #fbbf24;
      margin-bottom: 6px;
    }
    h1 { font-size: 25px; font-weight: 800; letter-spacing: -0.02em; }
    .subtitle { color: #cbd5e1; font-size: 14px; margin-top: 4px; }
    .header-actions {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 10px;
    }
    .badge {
      background: rgba(245, 158, 11, 0.16);
      border: 1px solid rgba(245, 158, 11, 0.45);
      color: #fde68a;
      padding: 8px 14px;
      border-radius: 999px;
      font-size: 13px;
      font-weight: 600;
      white-space: nowrap;
    }
    .theme-btn {
      background: rgba(255, 255, 255, 0.1);
      border: 1px solid rgba(255, 255, 255, 0.25);
      color: #f8fafc;
      padding: 8px 14px;
      border-radius: 999px;
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
      transition: transform 0.15s ease, background 0.2s ease, border-color 0.2s ease;
    }
    .theme-btn:hover {
      background: rgba(255, 255, 255, 0.2);
      border-color: #fbbf24;
      transform: translateY(-1px);
    }
    .theme-btn:active { transform: scale(0.96); }
    main {
      max-width: 1340px;
      margin: 0 auto;
      padding: 24px 24px 48px;
    }
    .kpi-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(225px, 1fr));
      gap: 16px;
      margin-bottom: 24px;
    }
    .kpi-card {
      position: relative;
      overflow: hidden;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 18px 20px;
      box-shadow: var(--shadow);
      cursor: pointer;
      opacity: 0;
      animation: fadeSlideUp 0.55s cubic-bezier(0.16, 1, 0.3, 1) forwards;
      animation-delay: var(--delay, 0ms);
      transition: transform 0.22s cubic-bezier(0.16, 1, 0.3, 1),
                  box-shadow 0.22s ease,
                  border-color 0.22s ease,
                  background 0.3s ease;
    }
    .kpi-card:hover {
      transform: translateY(-4px);
      border-color: var(--amber);
      box-shadow: var(--shadow-hover);
    }
    .kpi-card:active { transform: translateY(-1px) scale(0.99); }
    .kpi-top {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
    }
    .kpi-label {
      font-size: 11.5px;
      font-weight: 700;
      text-transform: uppercase;
      color: var(--muted);
      letter-spacing: 0.04em;
    }
    .kpi-hint {
      font-size: 11px;
      font-weight: 700;
      color: var(--amber);
      opacity: 0;
      transform: translateX(-4px);
      transition: opacity 0.2s ease, transform 0.2s ease;
    }
    .kpi-card:hover .kpi-hint { opacity: 1; transform: translateX(0); }
    .kpi-value {
      font-size: 29px;
      font-weight: 800;
      margin: 6px 0 4px;
      color: var(--navy);
      font-variant-numeric: tabular-nums;
    }
    .kpi-sub { font-size: 13px; color: var(--slate); }
    .ripple {
      position: absolute;
      width: 60px;
      height: 60px;
      border-radius: 50%;
      background: rgba(245, 158, 11, 0.25);
      transform: scale(0);
      animation: rippleOut 0.55s ease-out;
      pointer-events: none;
    }
    .delta-pos { color: var(--green); font-weight: 700; }
    .delta-neg { color: var(--red); font-weight: 700; }
    .delta-amber { color: var(--amber); font-weight: 700; }
    .tabs {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      margin-bottom: 20px;
      border-bottom: 1px solid var(--border);
      padding-bottom: 12px;
    }
    .tab-btn {
      background: var(--surface);
      border: 1px solid var(--border);
      color: var(--slate);
      padding: 9px 16px;
      border-radius: 9px;
      font-size: 13.5px;
      font-weight: 600;
      cursor: pointer;
      transition: transform 0.14s ease, background 0.2s ease, color 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
    }
    .tab-btn:hover {
      border-color: var(--amber);
      color: var(--navy);
      transform: translateY(-1px);
    }
    .tab-btn:active { transform: scale(0.97); }
    .tab-btn.active {
      background: #0f172a;
      color: #ffffff;
      border-color: #f59e0b;
      box-shadow: 0 4px 12px rgba(15, 23, 42, 0.18);
    }
    html[data-theme="dark"] .tab-btn.active {
      background: #f59e0b;
      color: #0f172a;
      border-color: #fbbf24;
    }
    .tab-panel { display: none; }
    .tab-panel.active {
      display: block;
      animation: fadeSlideUp 0.35s cubic-bezier(0.16, 1, 0.3, 1);
    }
    .grid-2 {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(520px, 1fr));
      gap: 20px;
      margin-bottom: 20px;
    }
    .card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 20px;
      box-shadow: var(--shadow);
      margin-bottom: 20px;
      transition: transform 0.22s ease, box-shadow 0.22s ease, border-color 0.22s ease, background 0.3s ease;
    }
    .card:hover {
      box-shadow: var(--shadow-hover);
    }
    .card.pulse-highlight {
      border-color: var(--amber);
      animation: pulseRing 1.1s ease-out;
    }
    .card-header {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: flex-start;
      gap: 12px;
      margin-bottom: 10px;
    }
    .card h2 { font-size: 16px; font-weight: 700; margin-bottom: 3px; }
    .card p.desc { font-size: 13px; color: var(--muted); margin-bottom: 6px; }
    .control-bar {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 8px;
      margin-bottom: 12px;
    }
    .pill-group {
      display: inline-flex;
      flex-wrap: wrap;
      gap: 6px;
      background: var(--surface-alt);
      padding: 4px;
      border-radius: 10px;
      border: 1px solid var(--border);
    }
    .pill-btn {
      background: transparent;
      border: none;
      color: var(--slate);
      padding: 6px 12px;
      border-radius: 7px;
      font-size: 12.5px;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.16s ease;
    }
    .pill-btn:hover { color: var(--navy); background: var(--amber-soft); }
    .pill-btn:active { transform: scale(0.96); }
    .pill-btn.active {
      background: var(--blue);
      color: #ffffff;
      box-shadow: 0 2px 6px rgba(37, 99, 235, 0.28);
    }
    .insight-banner {
      background: var(--surface-alt);
      border-left: 4px solid var(--amber);
      border-radius: 8px;
      padding: 11px 14px;
      font-size: 13px;
      color: var(--slate);
      margin-bottom: 14px;
      transition: background 0.25s ease, border-color 0.25s ease;
    }
    .insight-banner strong { color: var(--navy); }
    .search-input {
      background: var(--surface-alt);
      border: 1px solid var(--border);
      color: var(--text);
      padding: 8px 13px;
      border-radius: 9px;
      font-size: 13px;
      min-width: 240px;
      outline: none;
      transition: border-color 0.2s ease, box-shadow 0.2s ease;
    }
    .search-input:focus {
      border-color: var(--blue);
      box-shadow: 0 0 0 3px var(--blue-soft);
    }
    .plot { width: 100%; height: 400px; }
    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 13px;
    }
    th, td {
      padding: 10px 12px;
      border-bottom: 1px solid var(--border);
      text-align: left;
      transition: background 0.15s ease;
    }
    th {
      background: var(--th-bg);
      font-weight: 700;
      color: var(--navy);
      font-size: 11.5px;
      text-transform: uppercase;
      letter-spacing: 0.03em;
      user-select: none;
    }
    th.sortable { cursor: pointer; }
    th.sortable:hover { color: var(--blue); }
    td.num, th.num { text-align: right; font-variant-numeric: tabular-nums; }
    tbody tr { cursor: pointer; }
    tbody tr:hover td { background: var(--blue-soft); }
    tbody tr.selected-row td { background: var(--amber-soft); font-weight: 600; }
    .progress-wrap {
      background: var(--surface-alt);
      border: 1px solid var(--border);
      border-radius: 999px;
      height: 14px;
      overflow: hidden;
      margin: 10px 0 14px;
    }
    .progress-fill {
      height: 100%;
      width: 0%;
      border-radius: 999px;
      background: linear-gradient(90deg, #059669 0%, #10b981 60%, #fbbf24 100%);
      transition: width 1.1s cubic-bezier(0.16, 1, 0.3, 1);
    }
    footer {
      text-align: center;
      color: var(--muted);
      font-size: 12.5px;
      margin-top: 24px;
    }
    @media (max-width: 640px) {
      .grid-2 { grid-template-columns: 1fr; }
      .search-input { width: 100%; }
    }
  </style>
</head>
<body>
  <header>
    <div class="header-inner">
      <div>
        <div class="eyebrow">NYC TLC Yellow Taxi Portfolio Analytics</div>
        <h1>Revenue, Demand &amp; Congestion Pricing Impact (Q1 2024 vs. Q1 2025)</h1>
        <div class="subtitle">Interactive DuckDB + Plotly Executive Dashboard &bull; Click KPI cards, heatmap cells, filters &amp; table rows</div>
      </div>
      <div class="header-actions">
        <div class="badge" id="record-badge">Loading audit stats...</div>
        <button class="theme-btn" id="theme-toggle" type="button">Dark Mode</button>
      </div>
    </div>
  </header>

  <main>
    <section class="kpi-grid" id="kpi-grid"></section>

    <nav class="tabs">
      <button class="tab-btn active" data-tab="overview">Overview &amp; Congestion Pricing</button>
      <button class="tab-btn" data-tab="demand">Demand &amp; Speed Patterns</button>
      <button class="tab-btn" data-tab="zones">Zones &amp; Corridors</button>
      <button class="tab-btn" data-tab="pricing">Pricing &amp; Tipping</button>
      <button class="tab-btn" data-tab="quality">Data Quality Audit</button>
    </nav>

    <section id="tab-overview" class="tab-panel active">
      <div class="card" id="card-monthly-controls">
        <div class="card-header">
          <div>
            <h2>Monthly Performance Filter</h2>
            <p class="desc">Click a month below to spotlight its bars and inspect exact YoY growth across both charts.</p>
          </div>
          <div class="pill-group" id="overview-month-pills">
            <button class="pill-btn active" data-month="all">All Q1</button>
            <button class="pill-btn" data-month="1">January</button>
            <button class="pill-btn" data-month="2">February</button>
            <button class="pill-btn" data-month="3">March</button>
          </div>
        </div>
        <div class="insight-banner" id="month-insight-banner"></div>
        <div class="grid-2" style="margin-bottom: 0;">
          <div>
            <h2 style="font-size:15px;">Monthly Trip Volume (Q1 2024 vs. Q1 2025)</h2>
            <div id="plot-monthly-trips" class="plot" style="height:350px;"></div>
          </div>
          <div>
            <h2 style="font-size:15px;">Monthly Gross Revenue (Q1 2024 vs. Q1 2025)</h2>
            <div id="plot-monthly-rev" class="plot" style="height:350px;"></div>
          </div>
        </div>
      </div>

      <div class="card" id="card-daily-cbd">
        <div class="card-header">
          <div>
            <h2>Daily Trip Trend &amp; CBD Congestion Fee Launch (Jan 5, 2025)</h2>
            <p class="desc">Compare smoothed weekly trends or inspect raw daily swings alongside Q1 2025 CBD fee revenue.</p>
          </div>
          <div class="pill-group" id="daily-mode">
            <button class="pill-btn active" data-mode="ma7">7-Day Rolling Avg</button>
            <button class="pill-btn" data-mode="raw">Raw Daily</button>
          </div>
        </div>
        <div id="plot-daily-cbd" class="plot" style="height: 480px;"></div>
      </div>
    </section>

    <section id="tab-demand" class="tab-panel">
      <div class="card" id="card-heatmap">
        <div class="card-header">
          <div>
            <h2>Temporal Demand &amp; Speed Heatmap (Day of Week &times; Pickup Hour)</h2>
            <p class="desc">Switch periods or metrics, and <strong>click any cell</strong> to inspect exact shift economics below.</p>
          </div>
          <div class="control-bar" style="margin-bottom:0;">
            <div class="pill-group" id="heatmap-period">
              <button class="pill-btn active" data-period="Q1 2025">Q1 2025</button>
              <button class="pill-btn" data-period="Q1 2024">Q1 2024</button>
            </div>
            <div class="pill-group" id="heatmap-metric">
              <button class="pill-btn active" data-metric="total_trips">Trips</button>
              <button class="pill-btn" data-metric="avg_speed_mph">Avg Speed (mph)</button>
              <button class="pill-btn" data-metric="avg_rev_per_min">Rev / Min ($)</button>
            </div>
          </div>
        </div>
        <div class="insight-banner" id="heatmap-inspector"></div>
        <div id="plot-heatmap" class="plot" style="height: 410px;"></div>
      </div>

      <div class="card">
        <div class="card-header">
          <div>
            <h2>Hourly Average Speed vs. Revenue per Minute</h2>
            <p class="desc">Evening rush compresses traffic below 10 mph, whereas early morning hours sustain higher speeds.</p>
          </div>
        </div>
        <div id="plot-hourly-speed" class="plot"></div>
      </div>
    </section>

    <section id="tab-zones" class="tab-panel">
      <div class="grid-2">
        <div class="card" id="card-top-zones">
          <div class="card-header">
            <div>
              <h2>Top Pickup Zones (Q1 2024 vs. Q1 2025)</h2>
              <p class="desc">Filter by borough or switch between Gross Revenue and Trip Volume.</p>
            </div>
            <div class="control-bar" style="margin-bottom:0;">
              <div class="pill-group" id="zone-borough">
                <button class="pill-btn active" data-borough="ALL">All</button>
                <button class="pill-btn" data-borough="Manhattan">Manhattan</button>
                <button class="pill-btn" data-borough="Queens">Queens</button>
              </div>
              <div class="pill-group" id="zone-metric">
                <button class="pill-btn active" data-zmetric="revenue">Revenue</button>
                <button class="pill-btn" data-zmetric="trips">Trips</button>
              </div>
            </div>
          </div>
          <div id="plot-top-zones" class="plot" style="height: 460px;"></div>
        </div>

        <div class="card">
          <h2>Airport vs. City Trip Share &amp; Revenue Share (Q1 2025)</h2>
          <p class="desc">Airport trips account for 8.3% of rides yet generate nearly a quarter of total gross revenue.</p>
          <div id="plot-airport-city" class="plot" style="height: 460px;"></div>
        </div>
      </div>

      <div class="card" id="card-corridors">
        <div class="card-header">
          <div>
            <h2>Top 20 Origin &rarr; Destination Corridors</h2>
            <p class="desc">Search zones, click any column header to sort, or click a row to inspect YoY corridor performance.</p>
          </div>
          <input type="search" id="corridor-search" class="search-input" placeholder="Search zone or borough (e.g. JFK, Midtown)..." />
        </div>
        <div class="insight-banner" id="corridor-spotlight"></div>
        <div style="overflow-x:auto;">
          <table id="corridors-table"></table>
        </div>
      </div>
    </section>

    <section id="tab-pricing" class="tab-panel">
      <div class="grid-2">
        <div class="card" id="card-payment-mix">
          <h2>Payment Method Trip Share (Q1 2024 vs. Q1 2025)</h2>
          <p class="desc">App-dispatched Flex Fares jumped +10.19 pp YoY, displacing cash and traditional card swipes.</p>
          <div id="plot-payment-mix" class="plot"></div>
        </div>
        <div class="card" id="card-fare-tip">
          <div class="card-header">
            <div>
              <h2>Credit Card Tip % by Fare Tier</h2>
              <p class="desc">Credit-card-only analysis (cash tips are unrecorded in TLC meters).</p>
            </div>
            <div class="pill-group" id="tip-period">
              <button class="pill-btn active" data-tperiod="Q1 2025">Q1 2025</button>
              <button class="pill-btn" data-tperiod="Q1 2024">Q1 2024</button>
              <button class="pill-btn" data-tperiod="YOY">YoY Compare</button>
            </div>
          </div>
          <div id="plot-fare-tip" class="plot"></div>
        </div>
      </div>
    </section>

    <section id="tab-quality" class="tab-panel">
      <div class="grid-2">
        <div class="card">
          <h2>Data Quality Filtering Summary</h2>
          <p class="desc">Clean retention across 6 official monthly Parquet files before building <code>fact_trips</code>.</p>
          <div style="display:flex; justify-content:space-between; font-size:13px; font-weight:700;">
            <span>Clean Retention Rate</span>
            <span class="delta-pos" id="dq-retention-label"></span>
          </div>
          <div class="progress-wrap"><div class="progress-fill" id="dq-progress-fill"></div></div>
          <div id="plot-dq-bars" class="plot" style="height:350px;"></div>
        </div>
        <div class="card">
          <h2>Audit Rule Breakdown</h2>
          <p class="desc">Click any rule row below to inspect why those records were quarantined.</p>
          <div class="insight-banner" id="dq-rule-detail"></div>
          <table id="dq-table"></table>
        </div>
      </div>
    </section>

    <footer>
      Data Source: NYC Taxi &amp; Limousine Commission (TLC) Trip Record Data (Q1 2024 &amp; Q1 2025) &bull; DuckDB Warehouse &amp; Automated Pytest Verified
    </footer>
  </main>

  <script>
    const DATA = __DATA_JSON__;

    const STATE = {
      theme: "light",
      monthFilter: "all",
      dailyMode: "ma7",
      heatmapPeriod: "Q1 2025",
      heatmapMetric: "total_trips",
      selectedSlot: { dow: "Thu", hour: 18 },
      zoneBorough: "ALL",
      zoneMetric: "revenue",
      corridorQuery: "",
      corridorSortCol: "revenue_rank_2025",
      corridorSortAsc: true,
      selectedCorridorRank: 1,
      tipPeriod: "Q1 2025"
    };

    const fmtInt = (n) => Math.round(n).toLocaleString("en-US");
    const fmtM = (n) => "$" + (n / 1e6).toFixed(2) + "M";
    const fmtTripsM = (n) => (n / 1e6).toFixed(2) + "M";

    function themeColors() {
      const dark = STATE.theme === "dark";
      return {
        paper: dark ? "#111827" : "#ffffff",
        plot: dark ? "#111827" : "#ffffff",
        text: dark ? "#f1f5f9" : "#0f172a",
        grid: dark ? "#1f2937" : "#e2e8f0",
        slateBar: dark ? "#475569" : "#94a3b8",
        blue: dark ? "#60a5fa" : "#2563eb",
        amber: dark ? "#fbbf24" : "#f59e0b",
        green: dark ? "#34d399" : "#059669",
        red: dark ? "#fb7185" : "#e11d48",
        navyBar: dark ? "#f8fafc" : "#0f172a",
        hoverBg: dark ? "#1e293b" : "#0f172a"
      };
    }

    function getLayout(extra = {}) {
      const c = themeColors();
      return {
        paper_bgcolor: c.paper,
        plot_bgcolor: c.plot,
        font: { family: "Inter, Segoe UI, sans-serif", color: c.text },
        margin: { t: 22, r: 22, b: 46, l: 58 },
        hovermode: "closest",
        hoverlabel: { bgcolor: c.hoverBg, bordercolor: c.amber, font: { color: "#ffffff", size: 12.5 } },
        xaxis: { gridcolor: c.grid, zerolinecolor: c.grid, ...(extra.xaxis || {}) },
        yaxis: { gridcolor: c.grid, zerolinecolor: c.grid, ...(extra.yaxis || {}) },
        ...extra
      };
    }

    const PLOT_CFG = { responsive: true, displaylogo: false, displayModeBar: "hover" };

    function animateCounter(el, target, formatter, duration = 900) {
      const start = performance.now();
      function frame(now) {
        const progress = Math.min((now - start) / duration, 1);
        const eased = 1 - Math.pow(1 - progress, 3);
        el.textContent = formatter(target * eased);
        if (progress < 1) requestAnimationFrame(frame);
        else el.textContent = formatter(target);
      }
      requestAnimationFrame(frame);
    }

    function switchTabAndFocus(tabName, cardId) {
      document.querySelectorAll(".tab-btn").forEach(b => b.classList.toggle("active", b.dataset.tab === tabName));
      document.querySelectorAll(".tab-panel").forEach(p => p.classList.toggle("active", p.id === "tab-" + tabName));
      const panel = document.getElementById("tab-" + tabName);
      panel.querySelectorAll(".plot").forEach(el => Plotly.Plots.resize(el));
      if (cardId) {
        const targetCard = document.getElementById(cardId);
        if (targetCard) {
          targetCard.scrollIntoView({ behavior: "smooth", block: "center" });
          targetCard.classList.remove("pulse-highlight");
          void targetCard.offsetWidth;
          targetCard.classList.add("pulse-highlight");
        }
      }
    }

    function initHeaderAndKpis() {
      const dq = DATA.audit;
      const q24 = DATA.summary.q1_2024;
      const q25 = DATA.summary.q1_2025;
      const postCbd = DATA.summary.post_jan5_2025_cbd;

      document.getElementById("record-badge").textContent =
        `${fmtInt(dq.clean_rows)} Clean Trips (${dq.retention_pct.toFixed(2)}% of ${fmtInt(dq.raw_rows)} Raw)`;

      const cards = [
        {
          label: "Q1 2025 Clean Trips",
          raw: q25.total_trips,
          fmt: fmtTripsM,
          sub: `<span class="delta-pos">+${q25.yoy_trips_pct.toFixed(2)}% YoY</span> vs. ${fmtTripsM(q24.total_trips)} in Q1 2024`,
          tab: "overview",
          card: "card-monthly-controls"
        },
        {
          label: "Q1 2025 Gross Revenue",
          raw: q25.gross_revenue,
          fmt: fmtM,
          sub: `<span class="delta-pos">+${q25.yoy_revenue_pct.toFixed(2)}% YoY</span> vs. ${fmtM(q24.gross_revenue)} in Q1 2024`,
          tab: "overview",
          card: "card-monthly-controls"
        },
        {
          label: "Avg Total Fare (Q1 2025)",
          raw: q25.avg_total_amount,
          fmt: (v) => "$" + v.toFixed(2),
          sub: `<span class="${q25.yoy_avg_total_pct >= 0 ? 'delta-pos' : 'delta-neg'}">${q25.yoy_avg_total_pct >= 0 ? '+' : ''}${q25.yoy_avg_total_pct.toFixed(2)}% YoY</span> vs. $${q24.avg_total_amount.toFixed(2)}`,
          tab: "zones",
          card: "card-top-zones"
        },
        {
          label: "CBD Congestion Fees (Q1 2025)",
          raw: q25.total_cbd_fee,
          fmt: fmtM,
          sub: `<span class="delta-amber">${postCbd.post_launch_cbd_share_pct.toFixed(1)}%</span> of post-Jan 5 trips taxed`,
          tab: "overview",
          card: "card-daily-cbd"
        },
        {
          label: "Credit Card Avg Tip Rate",
          raw: q25.cc_avg_tip_pct,
          fmt: (v) => v.toFixed(2) + "%",
          sub: `<span class="delta-pos">+${q25.yoy_tip_pct_diff_pp.toFixed(2)} pp YoY</span> vs. ${q24.cc_avg_tip_pct.toFixed(2)}%`,
          tab: "pricing",
          card: "card-fare-tip"
        }
      ];

      const grid = document.getElementById("kpi-grid");
      grid.innerHTML = cards.map((c, idx) => `
        <div class="kpi-card" style="--delay: ${idx * 70}ms" data-tab="${c.tab}" data-card="${c.card}">
          <div class="kpi-top">
            <div class="kpi-label">${c.label}</div>
            <div class="kpi-hint">Inspect &rarr;</div>
          </div>
          <div class="kpi-value" id="kpi-val-${idx}">0</div>
          <div class="kpi-sub">${c.sub}</div>
        </div>
      `).join("");

      cards.forEach((c, idx) => {
        animateCounter(document.getElementById(`kpi-val-${idx}`), c.raw, c.fmt);
      });

      grid.querySelectorAll(".kpi-card").forEach(el => {
        el.addEventListener("click", (e) => {
          const rect = el.getBoundingClientRect();
          const ripple = document.createElement("span");
          ripple.className = "ripple";
          ripple.style.left = (e.clientX - rect.left - 30) + "px";
          ripple.style.top = (e.clientY - rect.top - 30) + "px";
          el.appendChild(ripple);
          setTimeout(() => ripple.remove(), 600);
          switchTabAndFocus(el.dataset.tab, el.dataset.card);
        });
      });
    }

    function renderMonthlyCharts() {
      const c = themeColors();
      const m24 = DATA.monthly.filter(r => r.pickup_year === 2024).sort((a,b) => a.month_num - b.month_num);
      const m25 = DATA.monthly.filter(r => r.pickup_year === 2025).sort((a,b) => a.month_num - b.month_num);
      const months = ["January", "February", "March"];
      const sel = STATE.monthFilter;
      const opacities = [1, 2, 3].map(m => (sel === "all" || Number(sel) === m ? 1.0 : 0.28));

      const banner = document.getElementById("month-insight-banner");
      if (sel === "all") {
        banner.innerHTML = `<strong>Full Q1 Summary:</strong> Trips grew <strong>+${DATA.summary.q1_2025.yoy_trips_pct.toFixed(2)}% YoY</strong> (${fmtTripsM(DATA.summary.q1_2024.total_trips)} &rarr; ${fmtTripsM(DATA.summary.q1_2025.total_trips)}) and gross revenue increased <strong>+${DATA.summary.q1_2025.yoy_revenue_pct.toFixed(2)}% YoY</strong> (${fmtM(DATA.summary.q1_2024.gross_revenue)} &rarr; ${fmtM(DATA.summary.q1_2025.gross_revenue)}).`;
      } else {
        const idx = Number(sel) - 1;
        const r24 = m24[idx];
        const r25 = m25[idx];
        banner.innerHTML = `<strong>${months[idx]} Spotlight:</strong> Clean trips rose <strong>+${r25.yoy_trips_pct.toFixed(2)}% YoY</strong> (${fmtInt(r24.total_trips)} &rarr; ${fmtInt(r25.total_trips)}), gross revenue climbed <strong>+${r25.yoy_revenue_pct.toFixed(2)}% YoY</strong> (${fmtM(r24.gross_revenue)} &rarr; ${fmtM(r25.gross_revenue)}), and <strong>${r25.pct_trips_with_cbd_fee.toFixed(1)}%</strong> of trips paid the CBD fee (${fmtM(r25.total_cbd_fee)}).`;
      }

      Plotly.react("plot-monthly-trips", [
        {
          x: months, y: m24.map(r => r.total_trips), name: "Q1 2024", type: "bar",
          marker: { color: c.slateBar, opacity: opacities },
          hovertemplate: "<b>%{x} 2024</b><br>Clean Trips: %{y:,.0f}<extra></extra>"
        },
        {
          x: months, y: m25.map(r => r.total_trips), name: "Q1 2025", type: "bar",
          marker: { color: c.amber, opacity: opacities },
          customdata: m25.map(r => r.yoy_trips_pct),
          hovertemplate: "<b>%{x} 2025</b><br>Clean Trips: %{y:,.0f}<br>YoY: +%{customdata:.2f}%<extra></extra>"
        }
      ], getLayout({ barmode: "group", yaxis: { title: "Clean Trips", gridcolor: c.grid } }), PLOT_CFG);

      Plotly.react("plot-monthly-rev", [
        {
          x: months, y: m24.map(r => r.gross_revenue), name: "Q1 2024", type: "bar",
          marker: { color: c.slateBar, opacity: opacities },
          hovertemplate: "<b>%{x} 2024</b><br>Gross Revenue: $%{y:,.0f}<extra></extra>"
        },
        {
          x: months, y: m25.map(r => r.gross_revenue), name: "Q1 2025", type: "bar",
          marker: { color: c.blue, opacity: opacities },
          customdata: m25.map(r => r.yoy_revenue_pct),
          hovertemplate: "<b>%{x} 2025</b><br>Gross Revenue: $%{y:,.0f}<br>YoY: +%{customdata:.2f}%<extra></extra>"
        }
      ], getLayout({ barmode: "group", yaxis: { title: "Gross Revenue ($)", tickprefix: "$", gridcolor: c.grid } }), PLOT_CFG);
    }

    function renderDailyChart() {
      const c = themeColors();
      const d24 = DATA.daily.filter(r => r.pickup_year === 2024 && r.month_day !== "02-29").sort((a,b) => a.month_day.localeCompare(b.month_day));
      const d25 = DATA.daily.filter(r => r.pickup_year === 2025).sort((a,b) => a.month_day.localeCompare(b.month_day));
      const rolling7 = (arr) => arr.map((_, i) => {
        const slice = arr.slice(Math.max(0, i - 6), i + 1);
        return slice.reduce((a, b) => a + b, 0) / slice.length;
      });
      const xDates = d25.map(r => "2025-" + r.month_day);
      const isMA = STATE.dailyMode === "ma7";
      const y24 = isMA ? rolling7(d24.map(r => r.total_trips)) : d24.map(r => r.total_trips);
      const y25 = isMA ? rolling7(d25.map(r => r.total_trips)) : d25.map(r => r.total_trips);
      const labelSuffix = isMA ? "(7d MA)" : "(Daily)";

      Plotly.react("plot-daily-cbd", [
        {
          x: xDates, y: y24, name: `Q1 2024 Trips ${labelSuffix}`, type: "scatter", mode: "lines",
          line: { color: c.slateBar, dash: "dash", width: 2 }, yaxis: "y2",
          hovertemplate: "<b>%{x|%b %d} (2024)</b><br>Trips: %{y:,.0f}<extra></extra>"
        },
        {
          x: xDates, y: y25, name: `Q1 2025 Trips ${labelSuffix}`, type: "scatter", mode: "lines",
          line: { color: c.blue, width: 2.6 }, fill: "tonexty", fillcolor: "rgba(37, 99, 235, 0.08)", yaxis: "y2",
          hovertemplate: "<b>%{x|%b %d, 2025}</b><br>Trips: %{y:,.0f}<extra></extra>"
        },
        {
          x: xDates, y: d25.map(r => r.total_cbd_fee), name: "Q1 2025 Daily CBD Fee ($)", type: "bar",
          marker: { color: c.amber, opacity: 0.85 }, yaxis: "y",
          customdata: d25.map(r => r.pct_trips_with_cbd_fee),
          hovertemplate: "<b>%{x|%b %d, 2025}</b><br>CBD Fee Collected: $%{y:,.0f}<br>Taxed Trips: %{customdata:.1f}%<extra></extra>"
        }
      ], getLayout({
        margin: { t: 28, r: 22, b: 44, l: 64 },
        yaxis: { domain: [0, 0.39], title: "CBD Fee ($)", tickprefix: "$", gridcolor: c.grid },
        yaxis2: { domain: [0.47, 1.0], title: `Trips ${labelSuffix}`, gridcolor: c.grid },
        shapes: [{ type: "line", x0: "2025-01-05", x1: "2025-01-05", y0: 0, y1: 1, yref: "paper", line: { color: c.red, width: 2, dash: "dot" } }],
        annotations: [{ x: "2025-01-05", y: 0.99, yref: "paper", text: "Jan 5, 2025: CBD Launch", showarrow: false, xanchor: "left", font: { color: c.red, size: 12 } }]
      }), PLOT_CFG);
    }

    function updateHeatmapInspector() {
      const slot = DATA.demand.find(
        r => r.period === STATE.heatmapPeriod && r.pickup_dow_name === STATE.selectedSlot.dow && r.pickup_hour === STATE.selectedSlot.hour
      );
      const el = document.getElementById("heatmap-inspector");
      if (!slot) {
        el.textContent = "Click any heatmap cell to inspect shift metrics.";
        return;
      }
      el.innerHTML = `<strong>Shift Spotlight (${slot.period} &bull; ${slot.pickup_dow_name} ${String(slot.pickup_hour).padStart(2, "0")}:00):</strong> ` +
        `<strong>${fmtInt(slot.total_trips)}</strong> trips &bull; ` +
        `<strong>${fmtM(slot.gross_revenue)}</strong> gross revenue &bull; ` +
        `<strong>$${slot.avg_total_amount.toFixed(2)}</strong> avg total &bull; ` +
        `<strong>${slot.avg_speed_mph.toFixed(2)} mph</strong> avg speed &bull; ` +
        `<strong>$${slot.avg_rev_per_min.toFixed(2)}/min</strong> throughput &bull; ` +
        `<strong>${slot.cc_avg_tip_pct.toFixed(2)}%</strong> CC tip rate`;
    }

    function renderDemand() {
      const c = themeColors();
      const rows = DATA.demand.filter(r => r.period === STATE.heatmapPeriod);
      const dows = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
      const hours = Array.from({ length: 24 }, (_, i) => i);
      const metric = STATE.heatmapMetric;
      const metricConfig = {
        total_trips: { title: "Trips", scale: "YlOrRd", rev: false, fmt: "%{z:,.0f} trips" },
        avg_speed_mph: { title: "Speed (mph)", scale: "Viridis", rev: false, fmt: "%{z:.2f} mph" },
        avg_rev_per_min: { title: "Rev/Min ($)", scale: "Blues", rev: false, fmt: "$%{z:.2f}/min" }
      }[metric];

      const z = dows.map((_, idx) => hours.map(h => {
        const row = rows.find(r => r.pickup_dow_num === idx + 1 && r.pickup_hour === h);
        return row ? row[metric] : 0;
      }));

      Plotly.react("plot-heatmap", [{
        z,
        x: hours.map(h => `${String(h).padStart(2, "0")}:00`),
        y: dows,
        type: "heatmap",
        colorscale: metricConfig.scale,
        reversescale: metricConfig.rev,
        colorbar: { title: metricConfig.title },
        hovertemplate: `<b>%{y} %{x} (${STATE.heatmapPeriod})</b><br>${metricConfig.fmt}<br><i>Click cell to inspect full shift KPIs</i><extra></extra>`
      }], getLayout({
        yaxis: { autorange: "reversed", gridcolor: c.grid },
        xaxis: { gridcolor: c.grid },
        margin: { t: 18, r: 20, b: 48, l: 55 }
      }), PLOT_CFG);

      const hmEl = document.getElementById("plot-heatmap");
      if (!hmEl.dataset.boundClick) {
        hmEl.on("plotly_click", (evt) => {
          if (evt && evt.points && evt.points.length) {
            const pt = evt.points[0];
            STATE.selectedSlot = { dow: pt.y, hour: parseInt(String(pt.x).split(":")[0], 10) };
            updateHeatmapInspector();
          }
        });
        hmEl.dataset.boundClick = "1";
      }
      updateHeatmapInspector();

      const hourly = hours.map(h => {
        const hRows = rows.filter(r => r.pickup_hour === h);
        const totTrips = hRows.reduce((s, r) => s + r.total_trips, 0);
        const wtSpeed = hRows.reduce((s, r) => s + r.avg_speed_mph * r.total_trips, 0) / totTrips;
        const wtRevMin = hRows.reduce((s, r) => s + r.avg_rev_per_min * r.total_trips, 0) / totTrips;
        return { h: `${String(h).padStart(2, "0")}:00`, speed: wtSpeed, revMin: wtRevMin };
      });

      Plotly.react("plot-hourly-speed", [
        {
          x: hourly.map(r => r.h), y: hourly.map(r => r.speed), name: `Avg Speed (${STATE.heatmapPeriod})`,
          type: "scatter", mode: "lines+markers", line: { color: c.blue, width: 2.5 },
          hovertemplate: "<b>%{x}</b><br>Avg Speed: %{y:.2f} mph<extra></extra>"
        },
        {
          x: hourly.map(r => r.h), y: hourly.map(r => r.revMin), name: `Rev / Min (${STATE.heatmapPeriod})`,
          type: "scatter", mode: "lines+markers", yaxis: "y2", line: { color: c.amber, width: 2.5 },
          hovertemplate: "<b>%{x}</b><br>Rev/Min: $%{y:.2f}<extra></extra>"
        }
      ], getLayout({
        yaxis: { title: "Avg Speed (mph)", gridcolor: c.grid },
        yaxis2: { title: "Revenue / Min ($)", overlaying: "y", side: "right", tickprefix: "$", gridcolor: c.grid }
      }), PLOT_CFG);
    }

    function renderZonesChart() {
      const c = themeColors();
      let filtered = [...DATA.zones];
      if (STATE.zoneBorough !== "ALL") {
        filtered = filtered.filter(r => r.pu_borough === STATE.zoneBorough);
      }
      const isRev = STATE.zoneMetric === "revenue";
      filtered.sort((a, b) => (isRev ? b.revenue_2025 - a.revenue_2025 : b.trips_2025 - a.trips_2025));
      const topN = filtered.slice(0, 15).reverse();

      Plotly.react("plot-top-zones", [
        {
          y: topN.map(r => r.pu_zone),
          x: topN.map(r => (isRev ? r.revenue_2024 : r.trips_2024)),
          name: "Q1 2024", type: "bar", orientation: "h",
          marker: { color: c.slateBar },
          hovertemplate: isRev ? "<b>%{y} (2024)</b><br>Revenue: $%{x:,.0f}<extra></extra>" : "<b>%{y} (2024)</b><br>Trips: %{x:,.0f}<extra></extra>"
        },
        {
          y: topN.map(r => r.pu_zone),
          x: topN.map(r => (isRev ? r.revenue_2025 : r.trips_2025)),
          name: "Q1 2025", type: "bar", orientation: "h",
          marker: { color: c.blue },
          customdata: topN.map(r => [isRev ? r.yoy_revenue_pct : r.yoy_trips_pct, r.pct_cbd_fee_2025]),
          hovertemplate: isRev
            ? "<b>%{y} (2025)</b><br>Revenue: $%{x:,.0f}<br>YoY: %{customdata[0]:+.2f}%<br>CBD Taxed: %{customdata[1]:.1f}%<extra></extra>"
            : "<b>%{y} (2025)</b><br>Trips: %{x:,.0f}<br>YoY: %{customdata[0]:+.2f}%<br>CBD Taxed: %{customdata[1]:.1f}%<extra></extra>"
        }
      ], getLayout({
        barmode: "group",
        margin: { t: 20, r: 24, b: 48, l: 195 },
        xaxis: { title: isRev ? "Gross Revenue ($)" : "Clean Trips", tickprefix: isRev ? "$" : "", gridcolor: c.grid }
      }), PLOT_CFG);
    }

    function renderCorridorsTable() {
      const q = STATE.corridorQuery.trim().toLowerCase();
      let rows = DATA.corridors.filter(r =>
        !q || r.corridor.toLowerCase().includes(q) || r.pu_borough.toLowerCase().includes(q) || r.do_borough.toLowerCase().includes(q)
      );
      const col = STATE.corridorSortCol;
      const dir = STATE.corridorSortAsc ? 1 : -1;
      rows.sort((a, b) => {
        if (typeof a[col] === "string") return a[col].localeCompare(b[col]) * dir;
        return (a[col] - b[col]) * dir;
      });

      const cols = [
        { key: "revenue_rank_2025", label: "Rank", num: false },
        { key: "corridor", label: "Corridor", num: false },
        { key: "trips_2025", label: "Q1 2025 Trips", num: true },
        { key: "yoy_trips_pct", label: "YoY Trips", num: true },
        { key: "revenue_2025", label: "Q1 2025 Revenue", num: true },
        { key: "avg_total_2025", label: "Avg Total", num: true },
        { key: "median_duration_2025", label: "Median Min", num: true },
        { key: "avg_speed_2025", label: "Avg Speed", num: true }
      ];

      const table = document.getElementById("corridors-table");
      table.innerHTML = `
        <thead>
          <tr>
            ${cols.map(c => {
              const arrow = STATE.corridorSortCol === c.key ? (STATE.corridorSortAsc ? " &#9650;" : " &#9660;") : "";
              return `<th class="sortable ${c.num ? 'num' : ''}" data-col="${c.key}">${c.label}${arrow}</th>`;
            }).join("")}
          </tr>
        </thead>
        <tbody>
          ${rows.length ? rows.map(r => `
            <tr data-rank="${r.revenue_rank_2025}" class="${r.revenue_rank_2025 === STATE.selectedCorridorRank ? 'selected-row' : ''}">
              <td>#${r.revenue_rank_2025}</td>
              <td><strong>${r.corridor}</strong></td>
              <td class="num">${fmtInt(r.trips_2025)}</td>
              <td class="num ${r.yoy_trips_pct >= 0 ? 'delta-pos' : 'delta-neg'}">${r.yoy_trips_pct >= 0 ? '+' : ''}${r.yoy_trips_pct.toFixed(1)}%</td>
              <td class="num">$${fmtInt(r.revenue_2025)}</td>
              <td class="num">$${r.avg_total_2025.toFixed(2)}</td>
              <td class="num">${r.median_duration_2025.toFixed(1)}m</td>
              <td class="num">${r.avg_speed_2025.toFixed(1)} mph</td>
            </tr>
          `).join("") : `<tr><td colspan="8" style="text-align:center; padding:18px; color:var(--muted);">No corridors match "${STATE.corridorQuery}".</td></tr>`}
        </tbody>
      `;

      const spot = DATA.corridors.find(r => r.revenue_rank_2025 === STATE.selectedCorridorRank) || rows[0];
      const spotEl = document.getElementById("corridor-spotlight");
      if (spot) {
        spotEl.innerHTML = `<strong>Corridor Spotlight (#${spot.revenue_rank_2025} ${spot.corridor}):</strong> ` +
          `Q1 2024: <strong>${fmtInt(spot.trips_2024)}</strong> trips ($${fmtInt(spot.revenue_2024)}) &rarr; ` +
          `Q1 2025: <strong>${fmtInt(spot.trips_2025)}</strong> trips ($${fmtInt(spot.revenue_2025)}, ` +
          `<span class="${spot.yoy_revenue_pct >= 0 ? 'delta-pos' : 'delta-neg'}">${spot.yoy_revenue_pct >= 0 ? '+' : ''}${spot.yoy_revenue_pct.toFixed(2)}% YoY</span>).`;
      }

      table.querySelectorAll("th.sortable").forEach(th => {
        th.addEventListener("click", () => {
          const clicked = th.dataset.col;
          if (STATE.corridorSortCol === clicked) STATE.corridorSortAsc = !STATE.corridorSortAsc;
          else { STATE.corridorSortCol = clicked; STATE.corridorSortAsc = clicked === "revenue_rank_2025" || clicked === "corridor"; }
          renderCorridorsTable();
        });
      });

      table.querySelectorAll("tbody tr[data-rank]").forEach(tr => {
        tr.addEventListener("click", () => {
          STATE.selectedCorridorRank = Number(tr.dataset.rank);
          renderCorridorsTable();
        });
      });
    }

    function renderZonesAndAirport() {
      const c = themeColors();
      renderZonesChart();
      const a25 = DATA.airport.filter(r => r.period === "Q1 2025");
      Plotly.react("plot-airport-city", [
        {
          x: a25.map(r => r.trip_segment), y: a25.map(r => r.trip_share_pct), name: "% of Trips",
          type: "bar", marker: { color: c.slateBar },
          customdata: a25.map(r => r.total_trips),
          hovertemplate: "<b>%{x}</b><br>Trip Share: %{y:.2f}%<br>Trips: %{customdata:,.0f}<extra></extra>"
        },
        {
          x: a25.map(r => r.trip_segment), y: a25.map(r => r.revenue_share_pct), name: "% of Revenue",
          type: "bar", marker: { color: c.navyBar },
          customdata: a25.map(r => [r.gross_revenue, r.avg_total_amount]),
          hovertemplate: "<b>%{x}</b><br>Revenue Share: %{y:.2f}%<br>Revenue: $%{customdata[0]:,.0f}<br>Avg Total: $%{customdata[1]:.2f}<extra></extra>"
        }
      ], getLayout({ barmode: "group", yaxis: { title: "Share (%)", ticksuffix: "%", gridcolor: c.grid } }), PLOT_CFG);
      renderCorridorsTable();
    }

    function renderPricing() {
      const c = themeColors();
      const labels = ["Credit Card", "Flex Fare / App", "Cash", "Dispute", "No Charge"];
      const getRow = (period, lbl) => DATA.payment.find(r => r.period === period && r.payment_label === lbl) || { trip_share_pct: 0, total_trips: 0, gross_revenue: 0 };

      Plotly.react("plot-payment-mix", [
        {
          x: labels, y: labels.map(l => getRow("Q1 2024", l).trip_share_pct), name: "Q1 2024",
          type: "bar", marker: { color: c.slateBar },
          customdata: labels.map(l => getRow("Q1 2024", l).total_trips),
          hovertemplate: "<b>%{x} (Q1 2024)</b><br>Share: %{y:.2f}%<br>Trips: %{customdata:,.0f}<extra></extra>"
        },
        {
          x: labels, y: labels.map(l => getRow("Q1 2025", l).trip_share_pct), name: "Q1 2025",
          type: "bar", marker: { color: c.blue },
          customdata: labels.map(l => getRow("Q1 2025", l).total_trips),
          hovertemplate: "<b>%{x} (Q1 2025)</b><br>Share: %{y:.2f}%<br>Trips: %{customdata:,.0f}<extra></extra>"
        }
      ], getLayout({ barmode: "group", yaxis: { title: "Trip Share (%)", ticksuffix: "%", gridcolor: c.grid } }), PLOT_CFG);

      const ft24 = DATA.fare_tip.filter(r => r.period === "Q1 2024").sort((a,b) => a.fare_bucket.localeCompare(b.fare_bucket));
      const ft25 = DATA.fare_tip.filter(r => r.period === "Q1 2025").sort((a,b) => a.fare_bucket.localeCompare(b.fare_bucket));
      const xLabels = ft25.map(r => r.fare_bucket.split(". ")[1]);

      let traces;
      if (STATE.tipPeriod === "YOY") {
        traces = [
          {
            x: xLabels, y: ft24.map(r => r.avg_tip_pct), name: "Q1 2024 Mean Tip %",
            type: "bar", marker: { color: c.slateBar },
            customdata: ft24.map(r => [r.avg_fare, r.avg_tip_amount, r.cc_trips]),
            hovertemplate: "<b>%{x} (Q1 2024)</b><br>Mean Tip: %{y:.2f}%<br>Avg Base Fare: $%{customdata[0]:.2f}<br>Avg Tip: $%{customdata[1]:.2f}<br>CC Trips: %{customdata[2]:,.0f}<extra></extra>"
          },
          {
            x: xLabels, y: ft25.map(r => r.avg_tip_pct), name: "Q1 2025 Mean Tip %",
            type: "bar", marker: { color: c.amber },
            customdata: ft25.map(r => [r.avg_fare, r.avg_tip_amount, r.cc_trips]),
            hovertemplate: "<b>%{x} (Q1 2025)</b><br>Mean Tip: %{y:.2f}%<br>Avg Base Fare: $%{customdata[0]:.2f}<br>Avg Tip: $%{customdata[1]:.2f}<br>CC Trips: %{customdata[2]:,.0f}<extra></extra>"
          }
        ];
      } else {
        const subset = STATE.tipPeriod === "Q1 2024" ? ft24 : ft25;
        traces = [
          {
            x: xLabels, y: subset.map(r => r.avg_tip_pct), name: `Mean Tip % (${STATE.tipPeriod})`,
            type: "bar", marker: { color: c.amber },
            customdata: subset.map(r => [r.avg_fare, r.avg_tip_amount, r.cc_trips, r.cc_trip_share_pct]),
            hovertemplate: "<b>%{x}</b><br>Mean Tip: %{y:.2f}%<br>Avg Base Fare: $%{customdata[0]:.2f}<br>Avg Tip: $%{customdata[1]:.2f}<br>CC Trips: %{customdata[2]:,.0f} (%{customdata[3]:.1f}%)<extra></extra>"
          },
          {
            x: xLabels, y: subset.map(r => r.median_tip_pct), name: `Median Tip % (${STATE.tipPeriod})`,
            type: "bar", marker: { color: c.green },
            customdata: subset.map(r => [r.avg_fare, r.avg_tip_amount]),
            hovertemplate: "<b>%{x}</b><br>Median Tip: %{y:.2f}%<br>Avg Base Fare: $%{customdata[0]:.2f}<br>Avg Tip: $%{customdata[1]:.2f}<extra></extra>"
          }
        ];
      }

      Plotly.react("plot-fare-tip", traces, getLayout({
        barmode: "group",
        yaxis: { title: "Tip % of Base Fare", ticksuffix: "%", gridcolor: c.grid }
      }), PLOT_CFG);
    }

    function renderQuality() {
      const c = themeColors();
      const dq = DATA.audit;
      document.getElementById("dq-retention-label").textContent = `${dq.retention_pct.toFixed(2)}% (${fmtInt(dq.clean_rows)} / ${fmtInt(dq.raw_rows)})`;
      setTimeout(() => {
        document.getElementById("dq-progress-fill").style.width = `${dq.retention_pct}%`;
      }, 120);

      const rules = [
        { key: "non_pos", label: "Non-positive fare or total (<= $0)", count: dq.non_positive_fare_or_total, note: "Voids, refunds, and zero-dollar adjustments excluded so averages stay valid." },
        { key: "dist", label: "Invalid distance (<= 0 or > 100 mi)", count: dq.invalid_distance, note: "Filters stationary meter tests and impossible GPS distance spikes." },
        { key: "dur", label: "Invalid trip duration (<= 0 or > 180 min)", count: dq.invalid_duration, note: "Removes unclosed shifts (>3 hrs) and zero-second duplicate pings." },
        { key: "speed", label: "Implausible average speed (> 80 mph)", count: dq.implausible_speed, note: "Catches timestamp/odometer mismatches exceeding highway plausibility." },
        { key: "neg_tip", label: "Negative tip amount (< $0)", count: dq.negative_tip, note: "Drops chargeback reversals with negative tip amounts." },
        { key: "outlier", label: "Extreme fare/tip outliers (>$500 / >$1,000)", count: dq.extreme_fare_outlier || 0, note: "Quarantines 267 extreme glitches including a corrupted $863,380 Dispute meter error on a 1.6-mi LGA trip." },
        { key: "window", label: "Out-of-window pickup timestamp", count: dq.out_of_window_pickup, note: "Excludes 46 stray records whose pickup timestamps fell outside Q1 2024 or Q1 2025." }
      ];

      Plotly.react("plot-dq-bars", [{
        y: rules.map(r => r.label).reverse(),
        x: rules.map(r => r.count).reverse(),
        type: "bar",
        orientation: "h",
        marker: { color: c.red },
        hovertemplate: "<b>%{y}</b><br>Flagged Rows: %{x:,.0f}<extra></extra>"
      }], getLayout({
        margin: { t: 16, r: 22, b: 44, l: 245 },
        xaxis: { title: "Flagged Raw Rows", gridcolor: c.grid }
      }), PLOT_CFG);

      const detailEl = document.getElementById("dq-rule-detail");
      detailEl.innerHTML = `<strong>Audit Highlight:</strong> ${rules[5].note}`;

      const dqTable = document.getElementById("dq-table");
      dqTable.innerHTML = `
        <thead><tr><th>Audit Check / Rule</th><th class="num">Row Count</th></tr></thead>
        <tbody>
          <tr data-note="All 6 monthly NYC TLC Yellow Taxi Parquet files unioned via DuckDB union_by_name = TRUE."><td><strong>Raw Rows Loaded (6 Parquet Files)</strong></td><td class="num"><strong>${fmtInt(dq.raw_rows)}</strong></td></tr>
          <tr data-note="Clean analytical rows written into fact_trips after passing all 7 validation gates."><td><strong>Clean Retained Rows (<code>fact_trips</code>)</strong></td><td class="num"><strong class="delta-pos">${fmtInt(dq.clean_rows)} (${dq.retention_pct.toFixed(2)}%)</strong></td></tr>
          ${rules.map(r => `<tr data-note="${r.note}"><td>${r.label}</td><td class="num">${fmtInt(r.count)}</td></tr>`).join("")}
        </tbody>
      `;

      dqTable.querySelectorAll("tbody tr").forEach(tr => {
        tr.addEventListener("click", () => {
          dqTable.querySelectorAll("tbody tr").forEach(row => row.classList.remove("selected-row"));
          tr.classList.add("selected-row");
          detailEl.innerHTML = `<strong>Rule Details:</strong> ${tr.dataset.note}`;
        });
      });
    }

    function renderAllCharts() {
      renderMonthlyCharts();
      renderDailyChart();
      renderDemand();
      renderZonesAndAirport();
      renderPricing();
      renderQuality();
    }

    function wireControls() {
      document.querySelectorAll(".tab-btn").forEach(btn => {
        btn.addEventListener("click", () => switchTabAndFocus(btn.dataset.tab, null));
      });

      document.getElementById("theme-toggle").addEventListener("click", () => {
        STATE.theme = STATE.theme === "light" ? "dark" : "light";
        document.documentElement.setAttribute("data-theme", STATE.theme);
        document.getElementById("theme-toggle").textContent = STATE.theme === "light" ? "Dark Mode" : "Light Mode";
        renderAllCharts();
      });

      document.querySelectorAll("#overview-month-pills .pill-btn").forEach(btn => {
        btn.addEventListener("click", () => {
          document.querySelectorAll("#overview-month-pills .pill-btn").forEach(b => b.classList.remove("active"));
          btn.classList.add("active");
          STATE.monthFilter = btn.dataset.month;
          renderMonthlyCharts();
        });
      });

      document.querySelectorAll("#daily-mode .pill-btn").forEach(btn => {
        btn.addEventListener("click", () => {
          document.querySelectorAll("#daily-mode .pill-btn").forEach(b => b.classList.remove("active"));
          btn.classList.add("active");
          STATE.dailyMode = btn.dataset.mode;
          renderDailyChart();
        });
      });

      document.querySelectorAll("#heatmap-period .pill-btn").forEach(btn => {
        btn.addEventListener("click", () => {
          document.querySelectorAll("#heatmap-period .pill-btn").forEach(b => b.classList.remove("active"));
          btn.classList.add("active");
          STATE.heatmapPeriod = btn.dataset.period;
          renderDemand();
        });
      });

      document.querySelectorAll("#heatmap-metric .pill-btn").forEach(btn => {
        btn.addEventListener("click", () => {
          document.querySelectorAll("#heatmap-metric .pill-btn").forEach(b => b.classList.remove("active"));
          btn.classList.add("active");
          STATE.heatmapMetric = btn.dataset.metric;
          renderDemand();
        });
      });

      document.querySelectorAll("#zone-borough .pill-btn").forEach(btn => {
        btn.addEventListener("click", () => {
          document.querySelectorAll("#zone-borough .pill-btn").forEach(b => b.classList.remove("active"));
          btn.classList.add("active");
          STATE.zoneBorough = btn.dataset.borough;
          renderZonesChart();
        });
      });

      document.querySelectorAll("#zone-metric .pill-btn").forEach(btn => {
        btn.addEventListener("click", () => {
          document.querySelectorAll("#zone-metric .pill-btn").forEach(b => b.classList.remove("active"));
          btn.classList.add("active");
          STATE.zoneMetric = btn.dataset.zmetric;
          renderZonesChart();
        });
      });

      document.getElementById("corridor-search").addEventListener("input", (e) => {
        STATE.corridorQuery = e.target.value;
        renderCorridorsTable();
      });

      document.querySelectorAll("#tip-period .pill-btn").forEach(btn => {
        btn.addEventListener("click", () => {
          document.querySelectorAll("#tip-period .pill-btn").forEach(b => b.classList.remove("active"));
          btn.classList.add("active");
          STATE.tipPeriod = btn.dataset.tperiod;
          renderPricing();
        });
      });
    }

    initHeaderAndKpis();
    wireControls();
    renderAllCharts();
  </script>
</body>
</html>
"""
    html = html_template.replace("__DATA_JSON__", data_json)
    (DASHBOARD_DIR / "index.html").write_text(html, encoding="utf-8")


def main() -> None:
    """Generate all 5 PNG charts and interactive dashboard/index.html."""
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    summary, frames = load_data()

    chart_01_monthly_yoy(frames["monthly"])
    chart_02_daily_congestion(frames["daily"], summary)
    chart_03_demand_heatmap(frames["demand"], summary)
    chart_04_zones_and_airports(frames["zones"], frames["airport"])
    chart_05_tipping_and_payment(frames["payment"], frames["fare_tip"])
    build_interactive_html(summary, frames)

    print("Generated 5 PNG charts in dashboard/charts/ and interactive dashboard/index.html")


if __name__ == "__main__":
    main()

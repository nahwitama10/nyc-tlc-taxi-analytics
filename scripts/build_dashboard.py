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
    payload = {
        "summary": summary,
        "audit": frames["audit"].to_dict(orient="records")[0],
        "period": frames["period"].to_dict(orient="records"),
        "monthly": frames["monthly"].to_dict(orient="records"),
        "daily": frames["daily"].to_dict(orient="records"),
        "demand": frames["demand"].to_dict(orient="records"),
        "payment": frames["payment"].to_dict(orient="records"),
        "fare_tip": frames["fare_tip"].to_dict(orient="records"),
        "zones": frames["zones"].to_dict(orient="records"),
        "corridors": frames["corridors"].to_dict(orient="records"),
        "airport": frames["airport"].to_dict(orient="records"),
    }
    data_json = json.dumps(payload)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>NYC Yellow Taxi Analytics | Q1 2024 vs. Q1 2025</title>
  <script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
  <style>
    :root {{
      --bg: #f8fafc;
      --surface: #ffffff;
      --navy: #0f172a;
      --slate: #475569;
      --muted: #64748b;
      --border: #e2e8f0;
      --amber: #f59e0b;
      --blue: #2563eb;
      --green: #059669;
      --red: #e11d48;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
      background: var(--bg);
      color: var(--navy);
      line-height: 1.5;
    }}
    header {{
      background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
      color: #fff;
      padding: 28px 32px 24px;
      border-bottom: 4px solid var(--amber);
    }}
    .header-inner {{
      max-width: 1320px;
      margin: 0 auto;
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: flex-end;
      gap: 16px;
    }}
    .eyebrow {{
      text-transform: uppercase;
      letter-spacing: 0.08em;
      font-size: 12px;
      font-weight: 700;
      color: var(--amber);
      margin-bottom: 6px;
    }}
    h1 {{ font-size: 26px; font-weight: 800; letter-spacing: -0.02em; }}
    .subtitle {{ color: #cbd5e1; font-size: 14px; margin-top: 4px; }}
    .badge {{
      background: rgba(245, 158, 11, 0.16);
      border: 1px solid rgba(245, 158, 11, 0.45);
      color: #fde68a;
      padding: 8px 14px;
      border-radius: 999px;
      font-size: 13px;
      font-weight: 600;
      white-space: nowrap;
    }}
    main {{
      max-width: 1320px;
      margin: 0 auto;
      padding: 24px 24px 48px;
    }}
    .kpi-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
      gap: 16px;
      margin-bottom: 24px;
    }}
    .kpi-card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 18px 20px;
      box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
    }}
    .kpi-label {{ font-size: 12px; font-weight: 700; text-transform: uppercase; color: var(--muted); letter-spacing: 0.04em; }}
    .kpi-value {{ font-size: 28px; font-weight: 800; margin: 6px 0 4px; color: var(--navy); }}
    .kpi-sub {{ font-size: 13px; color: var(--slate); }}
    .delta-pos {{ color: var(--green); font-weight: 700; }}
    .delta-neg {{ color: var(--red); font-weight: 700; }}
    .delta-amber {{ color: #b45309; font-weight: 700; }}
    .tabs {{
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      margin-bottom: 20px;
      border-bottom: 1px solid var(--border);
      padding-bottom: 12px;
    }}
    .tab-btn {{
      background: var(--surface);
      border: 1px solid var(--border);
      color: var(--slate);
      padding: 9px 16px;
      border-radius: 8px;
      font-size: 14px;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.15s ease;
    }}
    .tab-btn:hover {{ border-color: var(--navy); color: var(--navy); }}
    .tab-btn.active {{
      background: var(--navy);
      color: #fff;
      border-color: var(--navy);
    }}
    .tab-panel {{ display: none; }}
    .tab-panel.active {{ display: block; }}
    .grid-2 {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(520px, 1fr));
      gap: 20px;
      margin-bottom: 20px;
    }}
    .card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 20px;
      box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
      margin-bottom: 20px;
    }}
    .card h2 {{ font-size: 16px; font-weight: 700; margin-bottom: 4px; }}
    .card p.desc {{ font-size: 13px; color: var(--muted); margin-bottom: 12px; }}
    .plot {{ width: 100%; height: 400px; }}
    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 13px;
    }}
    th, td {{
      padding: 10px 12px;
      border-bottom: 1px solid var(--border);
      text-align: left;
    }}
    th {{
      background: #f1f5f9;
      font-weight: 700;
      color: var(--navy);
      font-size: 12px;
      text-transform: uppercase;
    }}
    td.num, th.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
    tr:hover td {{ background: #f8fafc; }}
    footer {{
      text-align: center;
      color: var(--muted);
      font-size: 12.5px;
      margin-top: 24px;
    }}
    @media (max-width: 640px) {{
      .grid-2 {{ grid-template-columns: 1fr; }}
    }}
  </style>
</head>
<body>
  <header>
    <div class="header-inner">
      <div>
        <div class="eyebrow">NYC TLC Yellow Taxi Portfolio Analytics</div>
        <h1>Revenue, Demand &amp; Congestion Pricing Impact (Q1 2024 vs. Q1 2025)</h1>
        <div class="subtitle">Built with DuckDB SQL, PyArrow, pandas &amp; Plotly on official NYC TLC trip records</div>
      </div>
      <div class="badge" id="record-badge">Loading audit stats...</div>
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
      <div class="grid-2">
        <div class="card">
          <h2>Monthly Trip Volume (Q1 2024 vs. Q1 2025)</h2>
          <p class="desc">Yellow taxi demand expanded YoY in every month of Q1 2025 despite congestion tolling.</p>
          <div id="plot-monthly-trips" class="plot"></div>
        </div>
        <div class="card">
          <h2>Monthly Gross Revenue (Q1 2024 vs. Q1 2025)</h2>
          <p class="desc">Total rider spend including fares, tips, surcharges, and CBD congestion fees.</p>
          <div id="plot-monthly-rev" class="plot"></div>
        </div>
      </div>
      <div class="card">
        <h2>Daily Trip Trend &amp; CBD Congestion Fee Launch (Jan 5, 2025)</h2>
        <p class="desc">7-day rolling trip average aligned YoY (top) paired with Q1 2025 daily CBD fee revenue (bottom).</p>
        <div id="plot-daily-cbd" class="plot" style="height: 480px;"></div>
      </div>
    </section>

    <section id="tab-demand" class="tab-panel">
      <div class="card">
        <h2>Q1 2025 Demand Heatmap (Day of Week &times; Pickup Hour)</h2>
        <p class="desc">Hover any hour-day cell to inspect trip volume, average speed, and revenue per minute.</p>
        <div id="plot-heatmap" class="plot" style="height: 430px;"></div>
      </div>
      <div class="card">
        <h2>Hourly Average Speed vs. Revenue per Minute (Q1 2025)</h2>
        <p class="desc">Lower afternoon speeds compress trip throughput while late-night/early-morning speeds peak.</p>
        <div id="plot-hourly-speed" class="plot"></div>
      </div>
    </section>

    <section id="tab-zones" class="tab-panel">
      <div class="grid-2">
        <div class="card">
          <h2>Top 15 Pickup Zones by Q1 2025 Revenue</h2>
          <p class="desc">Airports lead absolute ticket size while Midtown &amp; Lower Manhattan drive YoY volume growth.</p>
          <div id="plot-top-zones" class="plot" style="height: 460px;"></div>
        </div>
        <div class="card">
          <h2>Airport vs. City Trip Share &amp; Revenue Share (Q1 2025)</h2>
          <p class="desc">Airport trips account for less than a tenth of rides but nearly a quarter of gross revenue.</p>
          <div id="plot-airport-city" class="plot" style="height: 460px;"></div>
        </div>
      </div>
      <div class="card">
        <h2>Top 15 Origin &rarr; Destination Corridors (Q1 2025 Revenue Rank)</h2>
        <p class="desc">High-value airport corridors and Upper East Side intra-neighborhood shuttles.</p>
        <div style="overflow-x:auto;">
          <table id="corridors-table"></table>
        </div>
      </div>
    </section>

    <section id="tab-pricing" class="tab-panel">
      <div class="grid-2">
        <div class="card">
          <h2>Payment Method Trip Share (Q1 2024 vs. Q1 2025)</h2>
          <p class="desc">App-dispatched Flex Fare trips jumped significantly YoY, pulling share from cash and card swipes.</p>
          <div id="plot-payment-mix" class="plot"></div>
        </div>
        <div class="card">
          <h2>Credit Card Tip % by Fare Tier (Q1 2025)</h2>
          <p class="desc">Credit-card-only analysis (cash tips are unrecorded in TLC meters). Short rides show higher tip-to-base-fare %.</p>
          <div id="plot-fare-tip" class="plot"></div>
        </div>
      </div>
    </section>

    <section id="tab-quality" class="tab-panel">
      <div class="grid-2">
        <div class="card">
          <h2>Data Quality Filtering Summary</h2>
          <p class="desc">Records failing each deterministic SQL validation rule before entering <code>fact_trips</code>.</p>
          <div id="plot-dq-bars" class="plot"></div>
        </div>
        <div class="card">
          <h2>Audit Rule Breakdown</h2>
          <p class="desc">Exact row counts audited across 6 monthly TLC Parquet files.</p>
          <table id="dq-table"></table>
        </div>
      </div>
    </section>

    <footer>
      Data Source: NYC Taxi &amp; Limousine Commission (TLC) Trip Record Data (Q1 2024 &amp; Q1 2025) &bull; DuckDB Warehouse &amp; Automated Pytest Verified
    </footer>
  </main>

  <script>
    const DATA = {data_json};

    const fmtInt = (n) => Math.round(n).toLocaleString("en-US");
    const fmtM = (n) => "$" + (n / 1e6).toFixed(2) + "M";
    const fmtTripsM = (n) => (n / 1e6).toFixed(2) + "M";

    function initHeaderAndKpis() {{
      const dq = DATA.audit;
      const q24 = DATA.summary.q1_2024;
      const q25 = DATA.summary.q1_2025;
      const postCbd = DATA.summary.post_jan5_2025_cbd;

      document.getElementById("record-badge").textContent =
        `${{fmtInt(dq.clean_rows)}} Clean Trips (${{dq.retention_pct.toFixed(2)}}% of ${{fmtInt(dq.raw_rows)}} Raw)`;

      const cards = [
        {{
          label: "Q1 2025 Clean Trips",
          value: fmtTripsM(q25.total_trips),
          sub: `<span class="delta-pos">+${{q25.yoy_trips_pct.toFixed(2)}}% YoY</span> vs. ${{fmtTripsM(q24.total_trips)}} in Q1 2024`
        }},
        {{
          label: "Q1 2025 Gross Revenue",
          value: fmtM(q25.gross_revenue),
          sub: `<span class="delta-pos">+${{q25.yoy_revenue_pct.toFixed(2)}}% YoY</span> vs. ${{fmtM(q24.gross_revenue)}} in Q1 2024`
        }},
        {{
          label: "Avg Total Fare (Q1 2025)",
          value: "$" + q25.avg_total_amount.toFixed(2),
          sub: `<span class="${{q25.yoy_avg_total_pct >= 0 ? 'delta-pos' : 'delta-neg'}}">${{q25.yoy_avg_total_pct >= 0 ? '+' : ''}}${{q25.yoy_avg_total_pct.toFixed(2)}}% YoY</span> vs. $${{q24.avg_total_amount.toFixed(2)}}`
        }},
        {{
          label: "CBD Congestion Fees (Q1 2025)",
          value: fmtM(q25.total_cbd_fee),
          sub: `<span class="delta-amber">${{postCbd.post_launch_cbd_share_pct.toFixed(1)}}%</span> of post-Jan 5 trips taxed`
        }},
        {{
          label: "Credit Card Avg Tip Rate",
          value: q25.cc_avg_tip_pct.toFixed(2) + "%",
          sub: `<span class="delta-pos">+${{q25.yoy_tip_pct_diff_pp.toFixed(2)}} pp YoY</span> vs. ${{q24.cc_avg_tip_pct.toFixed(2)}}%`
        }}
      ];

      const grid = document.getElementById("kpi-grid");
      grid.innerHTML = cards.map(c => `
        <div class="kpi-card">
          <div class="kpi-label">${{c.label}}</div>
          <div class="kpi-value">${{c.value}}</div>
          <div class="kpi-sub">${{c.sub}}</div>
        </div>
      `).join("");
    }}

    const baseLayout = {{
      paper_bgcolor: "#ffffff",
      plot_bgcolor: "#ffffff",
      font: {{ family: "Inter, Segoe UI, sans-serif", color: "#0f172a" }},
      margin: {{ t: 24, r: 24, b: 48, l: 56 }},
      hovermode: "closest"
    }};

    function renderOverview() {{
      const m24 = DATA.monthly.filter(r => r.pickup_year === 2024).sort((a,b) => a.month_num - b.month_num);
      const m25 = DATA.monthly.filter(r => r.pickup_year === 2025).sort((a,b) => a.month_num - b.month_num);
      const months = ["January", "February", "March"];

      Plotly.newPlot("plot-monthly-trips", [
        {{ x: months, y: m24.map(r => r.total_trips), name: "Q1 2024", type: "bar", marker: {{ color: "#94a3b8" }} }},
        {{ x: months, y: m25.map(r => r.total_trips), name: "Q1 2025", type: "bar", marker: {{ color: "#f59e0b" }} }}
      ], {{ ...baseLayout, barmode: "group", yaxis: {{ title: "Clean Trips" }} }}, {{ responsive: true }});

      Plotly.newPlot("plot-monthly-rev", [
        {{ x: months, y: m24.map(r => r.gross_revenue), name: "Q1 2024", type: "bar", marker: {{ color: "#94a3b8" }} }},
        {{ x: months, y: m25.map(r => r.gross_revenue), name: "Q1 2025", type: "bar", marker: {{ color: "#2563eb" }} }}
      ], {{ ...baseLayout, barmode: "group", yaxis: {{ title: "Gross Revenue ($)", tickprefix: "$" }} }}, {{ responsive: true }});

      const d24 = DATA.daily.filter(r => r.pickup_year === 2024 && r.month_day !== "02-29").sort((a,b) => a.month_day.localeCompare(b.month_day));
      const d25 = DATA.daily.filter(r => r.pickup_year === 2025).sort((a,b) => a.month_day.localeCompare(b.month_day));
      const rolling7 = (arr) => arr.map((_, i) => {{
        const slice = arr.slice(Math.max(0, i - 6), i + 1);
        return slice.reduce((a, b) => a + b, 0) / slice.length;
      }});
      const xDates = d25.map(r => "2025-" + r.month_day);

      Plotly.newPlot("plot-daily-cbd", [
        {{ x: xDates, y: rolling7(d24.map(r => r.total_trips)), name: "Q1 2024 Trips (7d MA)", type: "scatter", mode: "lines", line: {{ color: "#64748b", dash: "dash", width: 2 }}, yaxis: "y2" }},
        {{ x: xDates, y: rolling7(d25.map(r => r.total_trips)), name: "Q1 2025 Trips (7d MA)", type: "scatter", mode: "lines", line: {{ color: "#2563eb", width: 2.5 }}, yaxis: "y2" }},
        {{ x: xDates, y: d25.map(r => r.total_cbd_fee), name: "Q1 2025 Daily CBD Fee ($)", type: "bar", marker: {{ color: "rgba(245, 158, 11, 0.8)" }}, yaxis: "y" }}
      ], {{
        ...baseLayout,
        margin: {{ t: 30, r: 24, b: 44, l: 64 }},
        yaxis: {{ domain: [0, 0.40], title: "CBD Fee ($)", tickprefix: "$" }},
        yaxis2: {{ domain: [0.48, 1.0], title: "Daily Trips (7d MA)" }},
        shapes: [{{ type: "line", x0: "2025-01-05", x1: "2025-01-05", y0: 0, y1: 1, yref: "paper", line: {{ color: "#e11d48", width: 2, dash: "dot" }} }}],
        annotations: [{{ x: "2025-01-05", y: 0.98, yref: "paper", text: "Jan 5: CBD Launch", showarrow: false, xanchor: "left", font: {{ color: "#e11d48", size: 12 }} }}]
      }}, {{ responsive: true }});
    }}

    function renderDemand() {{
      const d25 = DATA.demand.filter(r => r.period === "Q1 2025");
      const dows = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
      const hours = Array.from({{ length: 24 }}, (_, i) => i);
      const z = dows.map((_, idx) => hours.map(h => {{
        const row = d25.find(r => r.pickup_dow_num === idx + 1 && r.pickup_hour === h);
        return row ? row.total_trips : 0;
      }}));

      Plotly.newPlot("plot-heatmap", [{{
        z, x: hours.map(h => `${{String(h).padStart(2, "0")}}:00`), y: dows,
        type: "heatmap", colorscale: "YlOrRd"
      }}], {{ ...baseLayout, yaxis: {{ autorange: "reversed" }}, margin: {{ t: 20, r: 20, b: 50, l: 55 }} }}, {{ responsive: true }});

      const hourly = hours.map(h => {{
        const rows = d25.filter(r => r.pickup_hour === h);
        const totTrips = rows.reduce((s, r) => s + r.total_trips, 0);
        const wtSpeed = rows.reduce((s, r) => s + r.avg_speed_mph * r.total_trips, 0) / totTrips;
        const wtRevMin = rows.reduce((s, r) => s + r.avg_rev_per_min * r.total_trips, 0) / totTrips;
        return {{ h: `${{String(h).padStart(2, "0")}}:00`, speed: wtSpeed, revMin: wtRevMin }};
      }});

      Plotly.newPlot("plot-hourly-speed", [
        {{ x: hourly.map(r => r.h), y: hourly.map(r => r.speed), name: "Avg Speed (mph)", type: "scatter", mode: "lines+markers", line: {{ color: "#2563eb", width: 2.5 }} }},
        {{ x: hourly.map(r => r.h), y: hourly.map(r => r.revMin), name: "Rev / Minute ($)", type: "scatter", mode: "lines+markers", yaxis: "y2", line: {{ color: "#f59e0b", width: 2.5 }} }}
      ], {{
        ...baseLayout,
        yaxis: {{ title: "Avg Speed (mph)" }},
        yaxis2: {{ title: "Revenue / Min ($)", overlaying: "y", side: "right", tickprefix: "$" }}
      }}, {{ responsive: true }});
    }}

    function renderZones() {{
      const top15 = [...DATA.zones].sort((a,b) => a.revenue_rank_2025 - b.revenue_rank_2025).slice(0, 15).reverse();
      Plotly.newPlot("plot-top-zones", [
        {{ y: top15.map(r => r.pu_zone), x: top15.map(r => r.revenue_2024), name: "Q1 2024", type: "bar", orientation: "h", marker: {{ color: "#94a3b8" }} }},
        {{ y: top15.map(r => r.pu_zone), x: top15.map(r => r.revenue_2025), name: "Q1 2025", type: "bar", orientation: "h", marker: {{ color: "#2563eb" }} }}
      ], {{ ...baseLayout, barmode: "group", margin: {{ t: 20, r: 24, b: 48, l: 195 }}, xaxis: {{ title: "Gross Revenue ($)", tickprefix: "$" }} }}, {{ responsive: true }});

      const a25 = DATA.airport.filter(r => r.period === "Q1 2025");
      Plotly.newPlot("plot-airport-city", [
        {{ x: a25.map(r => r.trip_segment), y: a25.map(r => r.trip_share_pct), name: "% of Trips", type: "bar", marker: {{ color: "#94a3b8" }} }},
        {{ x: a25.map(r => r.trip_segment), y: a25.map(r => r.revenue_share_pct), name: "% of Revenue", type: "bar", marker: {{ color: "#0f172a" }} }}
      ], {{ ...baseLayout, barmode: "group", yaxis: {{ title: "Share (%)", ticksuffix: "%" }} }}, {{ responsive: true }});

      const corr = [...DATA.corridors].sort((a,b) => a.revenue_rank_2025 - b.revenue_rank_2025).slice(0, 15);
      document.getElementById("corridors-table").innerHTML = `
        <thead>
          <tr>
            <th>Rank</th><th>Corridor</th><th class="num">Q1 2025 Trips</th><th class="num">YoY Trips</th>
            <th class="num">Q1 2025 Revenue</th><th class="num">Avg Total</th><th class="num">Median Min</th><th class="num">Avg Speed</th>
          </tr>
        </thead>
        <tbody>
          ${{corr.map(r => `
            <tr>
              <td>#${{r.revenue_rank_2025}}</td>
              <td><strong>${{r.corridor}}</strong></td>
              <td class="num">${{fmtInt(r.trips_2025)}}</td>
              <td class="num ${{r.yoy_trips_pct >= 0 ? 'delta-pos' : 'delta-neg'}}">${{r.yoy_trips_pct >= 0 ? '+' : ''}}${{r.yoy_trips_pct.toFixed(1)}}%</td>
              <td class="num">$${{fmtInt(r.revenue_2025)}}</td>
              <td class="num">$${{r.avg_total_2025.toFixed(2)}}</td>
              <td class="num">${{r.median_duration_2025.toFixed(1)}}m</td>
              <td class="num">${{r.avg_speed_2025.toFixed(1)}} mph</td>
            </tr>
          `).join("")}}
        </tbody>
      `;
    }}

    function renderPricing() {{
      const labels = ["Credit Card", "Flex Fare / App", "Cash", "Dispute", "No Charge"];
      const getShare = (period, lbl) => {{
        const row = DATA.payment.find(r => r.period === period && r.payment_label === lbl);
        return row ? row.trip_share_pct : 0;
      }};
      Plotly.newPlot("plot-payment-mix", [
        {{ x: labels, y: labels.map(l => getShare("Q1 2024", l)), name: "Q1 2024", type: "bar", marker: {{ color: "#94a3b8" }} }},
        {{ x: labels, y: labels.map(l => getShare("Q1 2025", l)), name: "Q1 2025", type: "bar", marker: {{ color: "#2563eb" }} }}
      ], {{ ...baseLayout, barmode: "group", yaxis: {{ title: "Trip Share (%)", ticksuffix: "%" }} }}, {{ responsive: true }});

      const ft25 = DATA.fare_tip.filter(r => r.period === "Q1 2025").sort((a,b) => a.fare_bucket.localeCompare(b.fare_bucket));
      const xLabels = ft25.map(r => r.fare_bucket.split(". ")[1]);
      Plotly.newPlot("plot-fare-tip", [
        {{ x: xLabels, y: ft25.map(r => r.avg_tip_pct), name: "Mean Tip %", type: "bar", marker: {{ color: "#f59e0b" }} }},
        {{ x: xLabels, y: ft25.map(r => r.median_tip_pct), name: "Median Tip %", type: "bar", marker: {{ color: "#059669" }} }}
      ], {{ ...baseLayout, barmode: "group", yaxis: {{ title: "Tip % of Base Fare", ticksuffix: "%" }} }}, {{ responsive: true }});
    }}

    function renderQuality() {{
      const dq = DATA.audit;
      const rules = [
        ["Non-Positive / Extreme Fare", dq.non_positive_fare_or_total + (dq.extreme_fare_outlier || 0)],
        ["Invalid Distance (<=0 or >100 mi)", dq.invalid_distance],
        ["Invalid Duration (<=0 or >180 min)", dq.invalid_duration],
        ["Implausible Speed (>80 mph)", dq.implausible_speed],
        ["Negative Tip (<$0)", dq.negative_tip],
        ["Out-of-Window Timestamp", dq.out_of_window_pickup]
      ];
      Plotly.newPlot("plot-dq-bars", [{{
        y: rules.map(r => r[0]).reverse(),
        x: rules.map(r => r[1]).reverse(),
        type: "bar",
        orientation: "h",
        marker: {{ color: "#e11d48" }}
      }}], {{ ...baseLayout, margin: {{ t: 20, r: 24, b: 48, l: 230 }}, xaxis: {{ title: "Flagged Raw Rows" }} }}, {{ responsive: true }});

      document.getElementById("dq-table").innerHTML = `
        <thead><tr><th>Metric / Audit Check</th><th class="num">Row Count</th></tr></thead>
        <tbody>
          <tr><td><strong>Raw Rows Loaded (6 Parquet Files)</strong></td><td class="num"><strong>${{fmtInt(dq.raw_rows)}}</strong></td></tr>
          <tr><td><strong>Clean Retained Rows (<code>fact_trips</code>)</strong></td><td class="num"><strong class="delta-pos">${{fmtInt(dq.clean_rows)}} (${{dq.retention_pct.toFixed(2)}}%)</strong></td></tr>
          <tr><td>Total Dropped Rows (overlapping checks possible)</td><td class="num">${{fmtInt(dq.dropped_rows)}}</td></tr>
          <tr><td>Out-of-window pickup timestamp</td><td class="num">${{fmtInt(dq.out_of_window_pickup)}}</td></tr>
          <tr><td>Invalid trip duration (&le;0 or &gt;180 min)</td><td class="num">${{fmtInt(dq.invalid_duration)}}</td></tr>
          <tr><td>Non-positive fare or total (&le;$0)</td><td class="num">${{fmtInt(dq.non_positive_fare_or_total)}}</td></tr>
          <tr><td>Extreme fare/tip outliers (fare &gt;$500, total &gt;$1,000)</td><td class="num">${{fmtInt(dq.extreme_fare_outlier || 0)}}</td></tr>
          <tr><td>Invalid distance (&le;0 or &gt;100 mi)</td><td class="num">${{fmtInt(dq.invalid_distance)}}</td></tr>
          <tr><td>Implausible average speed (&gt;80 mph)</td><td class="num">${{fmtInt(dq.implausible_speed)}}</td></tr>
          <tr><td>Negative tip amount (&lt;$0)</td><td class="num">${{fmtInt(dq.negative_tip)}}</td></tr>
        </tbody>
      `;
    }}

    document.querySelectorAll(".tab-btn").forEach(btn => {{
      btn.addEventListener("click", () => {{
        document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
        document.querySelectorAll(".tab-panel").forEach(p => p.classList.remove("active"));
        btn.classList.add("active");
        const target = document.getElementById("tab-" + btn.dataset.tab);
        target.classList.add("active");
        target.querySelectorAll(".plot").forEach(el => Plotly.Plots.resize(el));
      }});
    }});

    initHeaderAndKpis();
    renderOverview();
    renderDemand();
    renderZones();
    renderPricing();
    renderQuality();
  </script>
</body>
</html>
"""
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

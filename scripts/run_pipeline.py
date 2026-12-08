"""Execute the DuckDB SQL analytics pipeline and export processed CSV/JSON outputs."""

from __future__ import annotations

import json
import math
import os
import time
from pathlib import Path

import duckdb

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SQL_DIR = PROJECT_ROOT / "sql"
DB_PATH = PROJECT_ROOT / "data" / "warehouse.duckdb"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

SQL_FILES = [
    "01_staging_and_cleaning.sql",
    "02_kpi_yoy_congestion.sql",
    "03_demand_and_pricing.sql",
    "04_zones_and_corridors.sql",
]

EXPORT_TABLES = [
    "data_quality_audit",
    "kpi_period_summary",
    "kpi_monthly_trends",
    "kpi_daily_congestion_trend",
    "demand_hour_dow",
    "payment_and_tip_economics",
    "fare_bucket_tipping",
    "top_pickup_zones",
    "borough_flows",
    "top_corridors",
    "airport_vs_city",
]


def build_executive_summary(con: duckdb.DuckDBPyConnection) -> dict:
    """Compile headline KPIs and verified summary facts from DuckDB tables."""
    dq = con.execute("SELECT * FROM data_quality_audit").fetchdf().iloc[0].to_dict()
    periods = con.execute("SELECT * FROM kpi_period_summary ORDER BY pickup_year").fetchdf()
    q1_24 = periods[periods["pickup_year"] == 2024].iloc[0].to_dict()
    q1_25 = periods[periods["pickup_year"] == 2025].iloc[0].to_dict()

    top_zone = con.execute("SELECT * FROM top_pickup_zones ORDER BY revenue_rank_2025 LIMIT 1").fetchdf().iloc[0].to_dict()
    top_corridor = con.execute("SELECT * FROM top_corridors ORDER BY revenue_rank_2025 LIMIT 1").fetchdf().iloc[0].to_dict()

    peak_slot_25 = con.execute(
        """
        SELECT pickup_dow_name, pickup_hour, total_trips, avg_speed_mph
        FROM demand_hour_dow
        WHERE period = 'Q1 2025'
        ORDER BY total_trips DESC
        LIMIT 1
        """
    ).fetchdf().iloc[0].to_dict()

    post_cbd = con.execute(
        """
        SELECT
            COUNT(*) AS post_launch_trips,
            ROUND(SUM(cbd_congestion_fee), 2) AS post_launch_cbd_fee,
            ROUND(100.0 * AVG(CASE WHEN has_cbd_fee THEN 1.0 ELSE 0.0 END), 2) AS post_launch_cbd_share_pct
        FROM fact_trips
        WHERE pickup_date >= DATE '2025-01-05'
        """
    ).fetchdf().iloc[0].to_dict()

    airport_25 = con.execute(
        """
        SELECT * FROM airport_vs_city
        WHERE period = 'Q1 2025' AND trip_segment = 'Airport Trips'
        """
    ).fetchdf().iloc[0].to_dict()

    city_25 = con.execute(
        """
        SELECT * FROM airport_vs_city
        WHERE period = 'Q1 2025' AND trip_segment = 'City Trips'
        """
    ).fetchdf().iloc[0].to_dict()

    def clean_dict(d: dict) -> dict:
        out = {}
        for k, v in d.items():
            if hasattr(v, "item"):
                v = v.item()
            if isinstance(v, float) and math.isnan(v):
                v = None
            out[k] = v
        return out

    return {
        "data_quality": clean_dict(dq),
        "q1_2024": clean_dict(q1_24),
        "q1_2025": clean_dict(q1_25),
        "post_jan5_2025_cbd": clean_dict(post_cbd),
        "top_pickup_zone_2025": clean_dict(top_zone),
        "top_corridor_2025": clean_dict(top_corridor),
        "peak_demand_slot_2025": clean_dict(peak_slot_25),
        "airport_2025": clean_dict(airport_25),
        "city_2025": clean_dict(city_25),
    }


def main() -> None:
    """Run all SQL scripts sequentially, export CSV tables, and save executive_summary.json."""
    os.chdir(PROJECT_ROOT)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    # Start from a clean warehouse file so no stale tables remain.
    for stale in (DB_PATH, DB_PATH.with_suffix(".duckdb.wal")):
        if stale.exists():
            stale.unlink()

    start_all = time.perf_counter()
    con = duckdb.connect(str(DB_PATH))

    try:
        for sql_name in SQL_FILES:
            t0 = time.perf_counter()
            sql_text = (SQL_DIR / sql_name).read_text(encoding="utf-8")
            con.execute(sql_text)
            print(f"[SQL] Executed {sql_name} in {time.perf_counter() - t0:.2f}s")

        for table in EXPORT_TABLES:
            out_csv = PROCESSED_DIR / f"{table}.csv"
            con.execute(f"COPY {table} TO '{out_csv.as_posix()}' (HEADER, DELIMITER ',')")
            row_count = con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            print(f"[CSV] Exported {out_csv.name} ({row_count:,} rows)")

        summary = build_executive_summary(con)
        summary_path = PROCESSED_DIR / "executive_summary.json"
        summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
        print(f"[JSON] Saved {summary_path.name}")
    finally:
        con.close()

    elapsed = time.perf_counter() - start_all
    print(f"\nPipeline completed in {elapsed:.2f}s")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

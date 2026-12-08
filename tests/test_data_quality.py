"""Automated data quality and pipeline verification tests for NYC TLC analytics."""

from __future__ import annotations

import json
from pathlib import Path

import duckdb
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_ROOT / "data" / "warehouse.duckdb"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

EXPECTED_CSVS = [
    "data_quality_audit.csv",
    "kpi_period_summary.csv",
    "kpi_monthly_trends.csv",
    "kpi_daily_congestion_trend.csv",
    "demand_hour_dow.csv",
    "payment_and_tip_economics.csv",
    "fare_bucket_tipping.csv",
    "top_pickup_zones.csv",
    "borough_flows.csv",
    "top_corridors.csv",
    "airport_vs_city.csv",
]


def test_processed_outputs_exist_and_non_empty() -> None:
    """Every exported CSV and executive_summary.json must exist and contain data."""
    for filename in EXPECTED_CSVS:
        path = PROCESSED_DIR / filename
        assert path.exists(), f"Missing processed output: {path}"
        df = pd.read_csv(path)
        assert len(df) > 0, f"Empty processed CSV: {path}"

    summary_path = PROCESSED_DIR / "executive_summary.json"
    assert summary_path.exists(), "Missing executive_summary.json"

    def reject_non_standard(token: str) -> None:
        raise ValueError(f"Non-standard JSON constant found: {token}")

    summary = json.loads(summary_path.read_text(encoding="utf-8"), parse_constant=reject_non_standard)
    assert "q1_2024" in summary and "q1_2025" in summary


def test_data_quality_audit_bounds() -> None:
    """Verify raw volume (>10M rows), clean volume, and realistic retention rate."""
    audit = pd.read_csv(PROCESSED_DIR / "data_quality_audit.csv").iloc[0]
    assert audit["raw_rows"] > audit["clean_rows"] > 10_000_000
    assert 85.0 <= audit["retention_pct"] <= 99.9
    assert audit["raw_rows"] - audit["clean_rows"] == audit["dropped_rows"]


def test_fact_trips_invariants() -> None:
    """Check strict invariants inside DuckDB fact_trips table."""
    assert DB_PATH.exists(), "Missing DuckDB warehouse file"
    con = duckdb.connect(str(DB_PATH), read_only=True)
    try:
        violations = con.execute(
            """
            SELECT
                SUM(CASE WHEN fare_amount <= 0 OR fare_amount > 500 OR total_amount <= 0 OR total_amount > 1000 THEN 1 ELSE 0 END) AS bad_fare,
                SUM(CASE WHEN trip_distance <= 0 OR trip_distance > 100 THEN 1 ELSE 0 END) AS bad_dist,
                SUM(CASE WHEN duration_min <= 0 OR duration_min > 180 THEN 1 ELSE 0 END) AS bad_dur,
                SUM(CASE WHEN avg_speed_mph > 80 THEN 1 ELSE 0 END) AS bad_speed,
                SUM(CASE WHEN tip_amount < 0 OR tip_amount > 500 THEN 1 ELSE 0 END) AS bad_tip,
                SUM(CASE WHEN payment_type <> 1 AND tip_pct IS NOT NULL THEN 1 ELSE 0 END) AS bad_tip_pct,
                SUM(
                    CASE
                        WHEN NOT (
                            (pickup_date >= DATE '2024-01-01' AND pickup_date < DATE '2024-04-01')
                            OR (pickup_date >= DATE '2025-01-01' AND pickup_date < DATE '2025-04-01')
                        )
                        THEN 1
                        ELSE 0
                    END
                ) AS bad_window
            FROM fact_trips
            """
        ).fetchone()
    finally:
        con.close()

    assert violations == (0, 0, 0, 0, 0, 0, 0), f"Invariant violations found: {violations}"


def test_congestion_pricing_and_tip_rate() -> None:
    """Q1 2024 must have $0 CBD fee, Q1 2025 > $0, and realistic credit card tip %."""
    summary = pd.read_csv(PROCESSED_DIR / "kpi_period_summary.csv")
    q24 = summary[summary["pickup_year"] == 2024].iloc[0]
    q25 = summary[summary["pickup_year"] == 2025].iloc[0]

    assert q24["total_cbd_fee"] == 0.0
    assert q24["pct_trips_with_cbd_fee"] == 0.0
    assert q25["total_cbd_fee"] > 0.0
    assert q25["pct_trips_with_cbd_fee"] > 0.0
    assert 10.0 <= q24["cc_avg_tip_pct"] <= 35.0
    assert 10.0 <= q25["cc_avg_tip_pct"] <= 35.0

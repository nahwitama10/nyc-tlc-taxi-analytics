-- =============================================================================
-- 02_kpi_yoy_congestion.sql
-- Purpose: Executive Q1 2024 vs. Q1 2025 KPI summaries, monthly trends, and
--          daily congestion pricing impact around the Jan 5, 2025 launch.
-- =============================================================================

CREATE OR REPLACE TABLE kpi_period_summary AS
WITH base AS (
    SELECT
        period,
        pickup_year,
        COUNT(*) AS total_trips,
        ROUND(SUM(total_amount), 2) AS gross_revenue,
        ROUND(SUM(fare_amount), 2) AS base_fare_revenue,
        ROUND(SUM(tip_amount), 2) AS total_tips,
        ROUND(SUM(cbd_congestion_fee), 2) AS total_cbd_fee,
        ROUND(AVG(fare_amount), 2) AS avg_fare,
        ROUND(AVG(total_amount), 2) AS avg_total_amount,
        ROUND(MEDIAN(trip_distance), 2) AS median_distance_mi,
        ROUND(AVG(trip_distance), 2) AS avg_distance_mi,
        ROUND(MEDIAN(duration_min), 2) AS median_duration_min,
        ROUND(AVG(duration_min), 2) AS avg_duration_min,
        ROUND(AVG(avg_speed_mph), 2) AS avg_speed_mph,
        ROUND(AVG(tip_pct), 2) AS cc_avg_tip_pct,
        ROUND(100.0 * AVG(CASE WHEN has_cbd_fee THEN 1.0 ELSE 0.0 END), 2) AS pct_trips_with_cbd_fee,
        ROUND(100.0 * AVG(CASE WHEN payment_type = 1 THEN 1.0 ELSE 0.0 END), 2) AS cc_trip_share_pct
    FROM fact_trips
    GROUP BY period, pickup_year
)
SELECT
    period,
    pickup_year,
    total_trips,
    ROUND(
        100.0 * (total_trips - LAG(total_trips) OVER (ORDER BY pickup_year))
        / NULLIF(LAG(total_trips) OVER (ORDER BY pickup_year), 0),
        2
    ) AS yoy_trips_pct,
    gross_revenue,
    ROUND(
        100.0 * (gross_revenue - LAG(gross_revenue) OVER (ORDER BY pickup_year))
        / NULLIF(LAG(gross_revenue) OVER (ORDER BY pickup_year), 0),
        2
    ) AS yoy_revenue_pct,
    base_fare_revenue,
    total_tips,
    total_cbd_fee,
    avg_fare,
    avg_total_amount,
    ROUND(
        100.0 * (avg_total_amount - LAG(avg_total_amount) OVER (ORDER BY pickup_year))
        / NULLIF(LAG(avg_total_amount) OVER (ORDER BY pickup_year), 0),
        2
    ) AS yoy_avg_total_pct,
    median_distance_mi,
    avg_distance_mi,
    median_duration_min,
    avg_duration_min,
    avg_speed_mph,
    ROUND(avg_speed_mph - LAG(avg_speed_mph) OVER (ORDER BY pickup_year), 2) AS yoy_speed_diff_mph,
    cc_avg_tip_pct,
    ROUND(cc_avg_tip_pct - LAG(cc_avg_tip_pct) OVER (ORDER BY pickup_year), 2) AS yoy_tip_pct_diff_pp,
    pct_trips_with_cbd_fee,
    cc_trip_share_pct
FROM base
ORDER BY pickup_year;

CREATE OR REPLACE TABLE kpi_monthly_trends AS
WITH monthly AS (
    SELECT
        pickup_year,
        CAST(EXTRACT(MONTH FROM pickup_date) AS INTEGER) AS month_num,
        pickup_month,
        period,
        COUNT(*) AS total_trips,
        ROUND(SUM(total_amount), 2) AS gross_revenue,
        ROUND(SUM(cbd_congestion_fee), 2) AS total_cbd_fee,
        ROUND(AVG(total_amount), 2) AS avg_total_amount,
        ROUND(AVG(fare_amount), 2) AS avg_fare,
        ROUND(AVG(avg_speed_mph), 2) AS avg_speed_mph,
        ROUND(AVG(tip_pct), 2) AS cc_avg_tip_pct,
        ROUND(100.0 * AVG(CASE WHEN has_cbd_fee THEN 1.0 ELSE 0.0 END), 2) AS pct_trips_with_cbd_fee
    FROM fact_trips
    GROUP BY pickup_year, month_num, pickup_month, period
)
SELECT
    pickup_year,
    month_num,
    pickup_month,
    period,
    total_trips,
    ROUND(
        100.0 * (total_trips - LAG(total_trips) OVER (PARTITION BY month_num ORDER BY pickup_year))
        / NULLIF(LAG(total_trips) OVER (PARTITION BY month_num ORDER BY pickup_year), 0),
        2
    ) AS yoy_trips_pct,
    gross_revenue,
    ROUND(
        100.0 * (gross_revenue - LAG(gross_revenue) OVER (PARTITION BY month_num ORDER BY pickup_year))
        / NULLIF(LAG(gross_revenue) OVER (PARTITION BY month_num ORDER BY pickup_year), 0),
        2
    ) AS yoy_revenue_pct,
    total_cbd_fee,
    avg_total_amount,
    avg_fare,
    avg_speed_mph,
    cc_avg_tip_pct,
    pct_trips_with_cbd_fee
FROM monthly
ORDER BY pickup_month;

-- Daily metrics aligned by month_day so Jan-Mar 2024 vs Jan-Mar 2025 can be compared
-- directly around the Jan 5, 2025 NYC Congestion Pricing implementation.
CREATE OR REPLACE TABLE kpi_daily_congestion_trend AS
SELECT
    period,
    pickup_year,
    pickup_date,
    month_day,
    COUNT(*) AS total_trips,
    ROUND(SUM(total_amount), 2) AS gross_revenue,
    ROUND(SUM(cbd_congestion_fee), 2) AS total_cbd_fee,
    ROUND(AVG(total_amount), 2) AS avg_total_amount,
    ROUND(AVG(avg_speed_mph), 2) AS avg_speed_mph,
    ROUND(100.0 * AVG(CASE WHEN has_cbd_fee THEN 1.0 ELSE 0.0 END), 2) AS pct_trips_with_cbd_fee
FROM fact_trips
GROUP BY period, pickup_year, pickup_date, month_day
ORDER BY pickup_date;

-- =============================================================================
-- 04_zones_and_corridors.sql
-- Purpose: Pickup zone rankings, borough-to-borough flows, top origin-destination
--          corridors, and Airport vs. City trip economics.
-- =============================================================================

CREATE OR REPLACE TABLE top_pickup_zones AS
WITH zone_period AS (
    SELECT
        pu_location_id,
        pu_borough,
        pu_zone,
        period,
        COUNT(*) AS trips,
        ROUND(SUM(total_amount), 2) AS revenue,
        ROUND(AVG(total_amount), 2) AS avg_total_amount,
        ROUND(AVG(avg_speed_mph), 2) AS avg_speed_mph,
        ROUND(100.0 * AVG(CASE WHEN has_cbd_fee THEN 1.0 ELSE 0.0 END), 2) AS pct_cbd_fee
    FROM fact_trips
    GROUP BY pu_location_id, pu_borough, pu_zone, period
),
pivoted AS (
    SELECT
        pu_location_id,
        pu_borough,
        pu_zone,
        SUM(CASE WHEN period = 'Q1 2024' THEN trips ELSE 0 END) AS trips_2024,
        SUM(CASE WHEN period = 'Q1 2025' THEN trips ELSE 0 END) AS trips_2025,
        ROUND(SUM(CASE WHEN period = 'Q1 2024' THEN revenue ELSE 0 END), 2) AS revenue_2024,
        ROUND(SUM(CASE WHEN period = 'Q1 2025' THEN revenue ELSE 0 END), 2) AS revenue_2025,
        MAX(CASE WHEN period = 'Q1 2025' THEN avg_total_amount END) AS avg_total_2025,
        MAX(CASE WHEN period = 'Q1 2025' THEN avg_speed_mph END) AS avg_speed_2025,
        MAX(CASE WHEN period = 'Q1 2025' THEN pct_cbd_fee END) AS pct_cbd_fee_2025
    FROM zone_period
    GROUP BY pu_location_id, pu_borough, pu_zone
),
ranked AS (
    SELECT
        DENSE_RANK() OVER (ORDER BY revenue_2025 DESC) AS revenue_rank_2025,
        pu_location_id,
        pu_borough,
        pu_zone,
        trips_2024,
        trips_2025,
        ROUND(100.0 * (trips_2025 - trips_2024) / NULLIF(trips_2024, 0), 2) AS yoy_trips_pct,
        revenue_2024,
        revenue_2025,
        ROUND(100.0 * (revenue_2025 - revenue_2024) / NULLIF(revenue_2024, 0), 2) AS yoy_revenue_pct,
        avg_total_2025,
        avg_speed_2025,
        pct_cbd_fee_2025
    FROM pivoted
)
SELECT *
FROM ranked
WHERE revenue_rank_2025 <= 20
ORDER BY revenue_rank_2025;

CREATE OR REPLACE TABLE borough_flows AS
SELECT
    period,
    pu_borough,
    do_borough,
    COUNT(*) AS total_trips,
    ROUND(SUM(total_amount), 2) AS gross_revenue,
    ROUND(AVG(total_amount), 2) AS avg_total_amount,
    ROUND(AVG(trip_distance), 2) AS avg_distance_mi
FROM fact_trips
GROUP BY period, pu_borough, do_borough
ORDER BY period, total_trips DESC;

CREATE OR REPLACE TABLE top_corridors AS
WITH corridor_period AS (
    SELECT
        pu_zone,
        do_zone,
        pu_borough,
        do_borough,
        period,
        COUNT(*) AS trips,
        ROUND(SUM(total_amount), 2) AS revenue,
        ROUND(AVG(total_amount), 2) AS avg_total_amount,
        ROUND(MEDIAN(duration_min), 2) AS median_duration_min,
        ROUND(AVG(avg_speed_mph), 2) AS avg_speed_mph
    FROM fact_trips
    WHERE pu_zone <> 'Unknown'
      AND do_zone <> 'Unknown'
    GROUP BY pu_zone, do_zone, pu_borough, do_borough, period
),
pivoted AS (
    SELECT
        pu_zone || ' -> ' || do_zone AS corridor,
        pu_zone,
        do_zone,
        pu_borough,
        do_borough,
        SUM(CASE WHEN period = 'Q1 2024' THEN trips ELSE 0 END) AS trips_2024,
        SUM(CASE WHEN period = 'Q1 2025' THEN trips ELSE 0 END) AS trips_2025,
        ROUND(SUM(CASE WHEN period = 'Q1 2024' THEN revenue ELSE 0 END), 2) AS revenue_2024,
        ROUND(SUM(CASE WHEN period = 'Q1 2025' THEN revenue ELSE 0 END), 2) AS revenue_2025,
        MAX(CASE WHEN period = 'Q1 2025' THEN avg_total_amount END) AS avg_total_2025,
        MAX(CASE WHEN period = 'Q1 2025' THEN median_duration_min END) AS median_duration_2025,
        MAX(CASE WHEN period = 'Q1 2025' THEN avg_speed_mph END) AS avg_speed_2025
    FROM corridor_period
    GROUP BY pu_zone, do_zone, pu_borough, do_borough
),
ranked AS (
    SELECT
        ROW_NUMBER() OVER (ORDER BY revenue_2025 DESC) AS revenue_rank_2025,
        corridor,
        pu_zone,
        do_zone,
        pu_borough,
        do_borough,
        trips_2024,
        trips_2025,
        ROUND(100.0 * (trips_2025 - trips_2024) / NULLIF(trips_2024, 0), 2) AS yoy_trips_pct,
        revenue_2024,
        revenue_2025,
        ROUND(100.0 * (revenue_2025 - revenue_2024) / NULLIF(revenue_2024, 0), 2) AS yoy_revenue_pct,
        avg_total_2025,
        median_duration_2025,
        avg_speed_2025
    FROM pivoted
)
SELECT *
FROM ranked
WHERE revenue_rank_2025 <= 20
ORDER BY revenue_rank_2025;

CREATE OR REPLACE TABLE airport_vs_city AS
WITH seg AS (
    SELECT
        period,
        CASE WHEN is_airport_trip THEN 'Airport Trips' ELSE 'City Trips' END AS trip_segment,
        COUNT(*) AS total_trips,
        ROUND(SUM(total_amount), 2) AS gross_revenue,
        ROUND(SUM(cbd_congestion_fee), 2) AS total_cbd_fee,
        ROUND(AVG(fare_amount), 2) AS avg_fare,
        ROUND(AVG(total_amount), 2) AS avg_total_amount,
        ROUND(AVG(trip_distance), 2) AS avg_distance_mi,
        ROUND(AVG(duration_min), 2) AS avg_duration_min,
        ROUND(AVG(avg_speed_mph), 2) AS avg_speed_mph,
        ROUND(AVG(tip_pct), 2) AS cc_avg_tip_pct
    FROM fact_trips
    GROUP BY period, trip_segment
)
SELECT
    period,
    trip_segment,
    total_trips,
    ROUND(100.0 * total_trips / SUM(total_trips) OVER (PARTITION BY period), 2) AS trip_share_pct,
    gross_revenue,
    ROUND(100.0 * gross_revenue / SUM(gross_revenue) OVER (PARTITION BY period), 2) AS revenue_share_pct,
    total_cbd_fee,
    avg_fare,
    avg_total_amount,
    avg_distance_mi,
    avg_duration_min,
    avg_speed_mph,
    cc_avg_tip_pct
FROM seg
ORDER BY period, trip_segment;

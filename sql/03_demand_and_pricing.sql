-- =============================================================================
-- 03_demand_and_pricing.sql
-- Purpose: Temporal demand heatmap (day-of-week x hour-of-day), payment method
--          mix, and credit-card tipping economics across fare tiers.
-- =============================================================================

CREATE OR REPLACE TABLE demand_hour_dow AS
SELECT
    period,
    pickup_dow_num,
    pickup_dow_name,
    pickup_hour,
    COUNT(*) AS total_trips,
    ROUND(SUM(total_amount), 2) AS gross_revenue,
    ROUND(AVG(total_amount), 2) AS avg_total_amount,
    ROUND(AVG(avg_speed_mph), 2) AS avg_speed_mph,
    ROUND(AVG(rev_per_min), 2) AS avg_rev_per_min,
    ROUND(AVG(tip_pct), 2) AS cc_avg_tip_pct
FROM fact_trips
GROUP BY period, pickup_dow_num, pickup_dow_name, pickup_hour
ORDER BY period, pickup_dow_num, pickup_hour;

CREATE OR REPLACE TABLE payment_and_tip_economics AS
WITH agg AS (
    SELECT
        period,
        payment_label,
        COUNT(*) AS total_trips,
        ROUND(SUM(total_amount), 2) AS gross_revenue,
        ROUND(AVG(fare_amount), 2) AS avg_fare,
        ROUND(AVG(total_amount), 2) AS avg_total_amount,
        ROUND(AVG(tip_amount), 2) AS avg_tip_amount,
        ROUND(AVG(tip_pct), 2) AS cc_avg_tip_pct,
        ROUND(AVG(trip_distance), 2) AS avg_distance_mi
    FROM fact_trips
    GROUP BY period, payment_label
)
SELECT
    period,
    payment_label,
    total_trips,
    ROUND(100.0 * total_trips / SUM(total_trips) OVER (PARTITION BY period), 2) AS trip_share_pct,
    gross_revenue,
    ROUND(100.0 * gross_revenue / SUM(gross_revenue) OVER (PARTITION BY period), 2) AS revenue_share_pct,
    avg_fare,
    avg_total_amount,
    avg_tip_amount,
    cc_avg_tip_pct,
    avg_distance_mi
FROM agg
ORDER BY period, total_trips DESC;

CREATE OR REPLACE TABLE fare_bucket_tipping AS
WITH bucketed AS (
    SELECT
        period,
        CASE
            WHEN fare_amount < 10 THEN '1. Under $10'
            WHEN fare_amount < 20 THEN '2. $10 - $19.99'
            WHEN fare_amount < 35 THEN '3. $20 - $34.99'
            WHEN fare_amount < 60 THEN '4. $35 - $59.99'
            ELSE '5. $60+'
        END AS fare_bucket,
        fare_amount,
        tip_amount,
        tip_pct,
        total_amount
    FROM fact_trips
    WHERE payment_type = 1
)
SELECT
    period,
    fare_bucket,
    COUNT(*) AS cc_trips,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (PARTITION BY period), 2) AS cc_trip_share_pct,
    ROUND(AVG(fare_amount), 2) AS avg_fare,
    ROUND(AVG(tip_amount), 2) AS avg_tip_amount,
    ROUND(AVG(tip_pct), 2) AS avg_tip_pct,
    ROUND(MEDIAN(tip_pct), 2) AS median_tip_pct,
    ROUND(AVG(total_amount), 2) AS avg_total_amount
FROM bucketed
GROUP BY period, fare_bucket
ORDER BY period, fare_bucket;

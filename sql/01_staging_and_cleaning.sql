-- =============================================================================
-- 01_staging_and_cleaning.sql
-- Purpose: Load raw NYC TLC Yellow Taxi Parquet files (Q1 2024 & Q1 2025) and
--          Taxi Zone Lookup CSV, audit data quality rules, and build a clean,
--          enriched analytical fact table (fact_trips).
-- =============================================================================

CREATE OR REPLACE TABLE dim_zones AS
SELECT
    CAST(LocationID AS INTEGER) AS location_id,
    COALESCE(Borough, 'Unknown') AS borough,
    COALESCE(Zone, 'Unknown') AS zone,
    COALESCE(service_zone, 'Unknown') AS service_zone
FROM read_csv_auto('data/raw/taxi_zone_lookup.csv', header = TRUE);

-- Union Q1 2024 (19 columns) and Q1 2025 (20 columns, adding cbd_congestion_fee)
-- via union_by_name = TRUE so schema drift is handled explicitly.
CREATE OR REPLACE TABLE stg_trips_raw AS
SELECT
    VendorID AS vendor_id,
    tpep_pickup_datetime AS pickup_dt,
    tpep_dropoff_datetime AS dropoff_dt,
    COALESCE(passenger_count, 0) AS passenger_count,
    trip_distance,
    RatecodeID AS ratecode_id,
    PULocationID AS pu_location_id,
    DOLocationID AS do_location_id,
    payment_type,
    fare_amount,
    COALESCE(extra, 0.0) AS extra,
    COALESCE(mta_tax, 0.0) AS mta_tax,
    COALESCE(tip_amount, 0.0) AS tip_amount,
    COALESCE(tolls_amount, 0.0) AS tolls_amount,
    COALESCE(improvement_surcharge, 0.0) AS improvement_surcharge,
    total_amount,
    COALESCE(congestion_surcharge, 0.0) AS congestion_surcharge,
    COALESCE(Airport_fee, 0.0) AS airport_fee,
    COALESCE(cbd_congestion_fee, 0.0) AS cbd_congestion_fee,
    DATE_DIFF('second', tpep_pickup_datetime, tpep_dropoff_datetime) / 60.0 AS duration_min,
    filename AS source_file
FROM read_parquet('data/raw/yellow_tripdata_*.parquet', union_by_name = TRUE, filename = TRUE);

-- Flag each data quality check independently before filtering so stakeholders
-- can inspect exact rejection counts and retention rate.
CREATE OR REPLACE TABLE data_quality_audit AS
WITH flagged AS (
    SELECT
        NOT (
            (pickup_dt >= TIMESTAMP '2024-01-01 00:00:00' AND pickup_dt < TIMESTAMP '2024-04-01 00:00:00')
            OR (pickup_dt >= TIMESTAMP '2025-01-01 00:00:00' AND pickup_dt < TIMESTAMP '2025-04-01 00:00:00')
        ) AS is_out_of_window,
        (duration_min IS NULL OR duration_min <= 0 OR duration_min > 180) AS is_invalid_duration,
        (fare_amount IS NULL OR fare_amount <= 0 OR total_amount IS NULL OR total_amount <= 0) AS is_non_positive_fare,
        (trip_distance IS NULL OR trip_distance <= 0 OR trip_distance > 100) AS is_invalid_distance,
        (
            duration_min > 0
            AND trip_distance > 0
            AND (trip_distance / (duration_min / 60.0)) > 80.0
        ) AS is_implausible_speed,
        (tip_amount < 0) AS is_negative_tip,
        (fare_amount > 500 OR total_amount > 1000 OR tip_amount > 500) AS is_extreme_fare_outlier
    FROM stg_trips_raw
),
summary AS (
    SELECT
        COUNT(*) AS raw_rows,
        SUM(CASE WHEN is_out_of_window THEN 1 ELSE 0 END) AS out_of_window_pickup,
        SUM(CASE WHEN is_invalid_duration THEN 1 ELSE 0 END) AS invalid_duration,
        SUM(CASE WHEN is_non_positive_fare THEN 1 ELSE 0 END) AS non_positive_fare_or_total,
        SUM(CASE WHEN is_invalid_distance THEN 1 ELSE 0 END) AS invalid_distance,
        SUM(CASE WHEN is_implausible_speed THEN 1 ELSE 0 END) AS implausible_speed,
        SUM(CASE WHEN is_negative_tip THEN 1 ELSE 0 END) AS negative_tip,
        SUM(CASE WHEN is_extreme_fare_outlier THEN 1 ELSE 0 END) AS extreme_fare_outlier,
        SUM(
            CASE
                WHEN NOT is_out_of_window
                 AND NOT is_invalid_duration
                 AND NOT is_non_positive_fare
                 AND NOT is_invalid_distance
                 AND NOT is_implausible_speed
                 AND NOT is_negative_tip
                 AND NOT is_extreme_fare_outlier
                THEN 1
                ELSE 0
            END
        ) AS clean_rows
    FROM flagged
)
SELECT
    raw_rows,
    clean_rows,
    raw_rows - clean_rows AS dropped_rows,
    ROUND(100.0 * clean_rows / raw_rows, 2) AS retention_pct,
    out_of_window_pickup,
    invalid_duration,
    non_positive_fare_or_total,
    invalid_distance,
    implausible_speed,
    negative_tip,
    extreme_fare_outlier
FROM summary;

-- Build the clean, enriched analytical fact table.
CREATE OR REPLACE TABLE fact_trips AS
SELECT
    CASE
        WHEN EXTRACT(YEAR FROM s.pickup_dt) = 2024 THEN 'Q1 2024'
        ELSE 'Q1 2025'
    END AS period,
    CAST(EXTRACT(YEAR FROM s.pickup_dt) AS INTEGER) AS pickup_year,
    STRFTIME(s.pickup_dt, '%Y-%m') AS pickup_month,
    CAST(s.pickup_dt AS DATE) AS pickup_date,
    STRFTIME(s.pickup_dt, '%m-%d') AS month_day,
    CAST(EXTRACT(HOUR FROM s.pickup_dt) AS INTEGER) AS pickup_hour,
    CAST(EXTRACT(ISODOW FROM s.pickup_dt) AS INTEGER) AS pickup_dow_num, -- 1=Mon .. 7=Sun
    STRFTIME(s.pickup_dt, '%a') AS pickup_dow_name,
    EXTRACT(ISODOW FROM s.pickup_dt) IN (6, 7) AS is_weekend,

    s.vendor_id,
    s.passenger_count,
    s.ratecode_id,
    s.pu_location_id,
    s.do_location_id,
    COALESCE(pu.borough, 'Unknown') AS pu_borough,
    COALESCE(pu.zone, 'Unknown') AS pu_zone,
    COALESCE(pu.service_zone, 'Unknown') AS pu_service_zone,
    COALESCE(dz.borough, 'Unknown') AS do_borough,
    COALESCE(dz.zone, 'Unknown') AS do_zone,
    COALESCE(dz.service_zone, 'Unknown') AS do_service_zone,
    (
        s.pu_location_id IN (1, 132, 138)
        OR s.do_location_id IN (1, 132, 138)
        OR s.ratecode_id IN (2, 3)
    ) AS is_airport_trip,

    s.payment_type,
    CASE s.payment_type
        WHEN 1 THEN 'Credit Card'
        WHEN 2 THEN 'Cash'
        WHEN 0 THEN 'Flex Fare / App'
        WHEN 3 THEN 'No Charge'
        WHEN 4 THEN 'Dispute'
        ELSE 'Unknown'
    END AS payment_label,

    s.trip_distance,
    ROUND(s.duration_min, 2) AS duration_min,
    ROUND(s.trip_distance / (s.duration_min / 60.0), 2) AS avg_speed_mph,

    s.fare_amount,
    s.extra,
    s.mta_tax,
    s.tip_amount,
    s.tolls_amount,
    s.improvement_surcharge,
    s.congestion_surcharge,
    s.airport_fee,
    -- Defensive guard so pre-2025 trips never carry an accidental CBD fee
    CASE
        WHEN EXTRACT(YEAR FROM s.pickup_dt) >= 2025 THEN GREATEST(s.cbd_congestion_fee, 0.0)
        ELSE 0.0
    END AS cbd_congestion_fee,
    (
        EXTRACT(YEAR FROM s.pickup_dt) >= 2025
        AND s.cbd_congestion_fee > 0
    ) AS has_cbd_fee,
    s.total_amount,

    ROUND(s.total_amount / s.trip_distance, 4) AS rev_per_mile,
    ROUND(s.total_amount / s.duration_min, 4) AS rev_per_min,

    -- Credit-card-only tip % because cash tips are not recorded in TLC meters
    CASE
        WHEN s.payment_type = 1 AND s.fare_amount > 0 THEN ROUND(100.0 * s.tip_amount / s.fare_amount, 2)
        ELSE NULL
    END AS tip_pct
FROM stg_trips_raw AS s
LEFT JOIN dim_zones AS pu
    ON s.pu_location_id = pu.location_id
LEFT JOIN dim_zones AS dz
    ON s.do_location_id = dz.location_id
WHERE (
        (s.pickup_dt >= TIMESTAMP '2024-01-01 00:00:00' AND s.pickup_dt < TIMESTAMP '2024-04-01 00:00:00')
        OR (s.pickup_dt >= TIMESTAMP '2025-01-01 00:00:00' AND s.pickup_dt < TIMESTAMP '2025-04-01 00:00:00')
    )
  AND s.duration_min > 0
  AND s.duration_min <= 180
  AND s.fare_amount > 0
  AND s.fare_amount <= 500
  AND s.total_amount > 0
  AND s.total_amount <= 1000
  AND s.trip_distance > 0
  AND s.trip_distance <= 100
  AND (s.trip_distance / (s.duration_min / 60.0)) <= 80.0
  AND s.tip_amount >= 0
  AND s.tip_amount <= 500;

# NYC Yellow Taxi Revenue, Demand & Congestion Pricing Impact (Q1 2024 vs. Q1 2025)

An end-to-end Data Analytics portfolio project analyzing **20.75 million** official NYC Taxi & Limousine Commission (TLC) Yellow Taxi trip records across **Q1 2024 and Q1 2025** using **DuckDB SQL**, **Python** (`pandas`, `PyArrow`, `matplotlib`), **automated `pytest` data quality gates**, and a self-contained **Plotly.js interactive executive dashboard**.

> **Interactive Dashboard:** View the live dashboard at [nahwitama10.github.io/nyc-tlc-taxi-analytics/dashboard](https://nahwitama10.github.io/nyc-tlc-taxi-analytics/dashboard/) (once GitHub Pages is enabled) or open [`dashboard/index.html`](dashboard/index.html) locally in any browser (zero server required).

---

## Business Context & Analytical Question

On **January 5, 2025**, New York City launched the nation's first **Central Business District (CBD) Congestion Pricing** tolling program, adding a per-trip `cbd_congestion_fee` ($0.75 surcharge for Yellow Taxis entering or traveling within Manhattan south of 60th Street).

For fleet operators, taxi medallion owners, drivers, and urban mobility analysts, this policy shift raised four high-stakes questions:
1. **Did congestion pricing suppress Yellow Taxi demand or revenue** in Manhattan's core?
2. **How much CBD congestion fee revenue was collected**, and what share of trips incurred it?
3. **Where are the highest-value zones, corridors, and shift hours** for maximizing driver revenue per minute?
4. **How are payment channels and tipping economics shifting** between traditional card swipes, cash, and app-dispatched Flex Fares?

---

## Executive Summary (Q1 2024 vs. Q1 2025)

| KPI (Clean Trips) | Q1 2024 | Q1 2025 | YoY Change |
|---|---:|---:|---:|
| **Clean Trips** | 9,201,681 | 10,379,011 | **+12.79%** |
| **Gross Rider Revenue** | \$252.93M | \$281.77M | **+11.40%** |
| **Base Fare Revenue** | \$172.08M | \$191.13M | **+11.07%** |
| **Recorded Credit Card / App Tips** | \$30.84M | \$31.37M | **+1.72%** |
| **CBD Congestion Fees Collected** | \$0.00 | **\$5.57M** | New in 2025 |
| **% of Trips Incurring CBD Fee** | 0.00% | **71.58%** (74.01% post-Jan 5) | — |
| **Average Total Fare** | \$27.49 | \$27.15 | **-1.24%** |
| **Median Distance / Duration** | 1.74 mi / 12.13 min | 1.76 mi / 12.13 min | +0.02 mi / 0.00 min |
| **Average Speed** | 11.27 mph | 11.24 mph | **-0.03 mph** |
| **Credit Card Avg Tip % (of Base Fare)** | 25.59% | **26.25%** | **+0.66 pp** |

---

## Key Analytical Findings & Actionable Recommendations

### 1. Yellow Taxi Demand Expanded +12.79% YoY Despite Congestion Pricing
![Monthly YoY Performance](dashboard/charts/01_monthly_yoy_performance.png)
![Daily Congestion Pricing Impact](dashboard/charts/02_daily_congestion_impact.png)

* **Finding:** Clean trip volume grew year-over-year in every single month of Q1 2025: **January +13.38%** (2.87M to 3.25M), **February +13.99%** (2.90M to 3.30M), and **March +11.29%** (3.44M to 3.82M). Gross revenue rose **+11.40% YoY** to **\$281.77M**.
* **CBD Toll Reach:** Following the Jan 5, 2025 launch, **74.01%** of all Yellow Taxi trips incurred the CBD congestion fee, generating **\$5,571,694.50** in Q1 2025 alone. Meanwhile, average total fare actually ticked down **-1.24%** (\$27.49 to \$27.15) because short Manhattan trips grew faster than longer airport rides.
* **Recommendation:** Fleet managers should **not** pull capacity out of Midtown/Lower Manhattan over toll avoidance concerns—CBD zones such as **East Village (+18.79% trips)**, **Union Sq (+17.00% trips)**, and **East Chelsea (+12.42% trips)** posted the strongest growth in the city.

### 2. Temporal Demand Peaks vs. Speed Compression
![Q1 2025 Demand Heatmap](dashboard/charts/03_demand_heatmap.png)

* **Finding:** Peak demand occurs on **Thursday at 18:00** (**122,017** Q1 2025 trips), where heavy evening congestion compresses average traffic speed down to **9.25 mph**. A secondary high-volume window emerges late Friday and Saturday nights (22:00–00:00), while early-morning airport feeders (05:00–07:00) move at much higher speeds.
* **Recommendation:** Optimize driver shift schedules around **two distinct earning strategies**: high-turnover short Manhattan hops during **Thu/Fri 17:00–21:00**, and long-distance airport positioning during **early morning (05:00–08:00)** before Midtown speeds drop below 10 mph.

### 3. Airport Trips Are 8.3% of Volume but Generate 23.8% of Revenue
![Top Zones and Airport vs City Economics](dashboard/charts/04_top_zones_corridors.png)

* **Finding:** In Q1 2025, Airport trips (**863,524** rides, **8.32%** share) generated **\$67.03M** (**23.79%** of gross revenue) at **\$77.63** average ticket and **23.99 mph** average speed—more than **3.4×** the **\$22.57** average total fare of City trips (**91.68%** of volume, **10.08 mph**).
* **Diverging YoY Trends:** While Manhattan CBD pickup zones surged **+6% to +20% YoY** in revenue, **JFK Airport (-2.98% revenue)** and **LaGuardia Airport (-1.58% revenue)** saw modest YoY softening, and the #1 revenue corridor (`JFK Airport -> Outside of NYC`, **\$1.94M**, \$120.98 avg) dipped **-5.17% YoY**.
* **Recommendation:** Dispatchers should monitor app-dispatch competition at JFK/LGA and encourage return-trip matching rather than empty deadhead queues when Manhattan CBD street hail demand is growing +10%+ YoY.

### 4. App-Dispatched "Flex Fares" Surged +10.2 pp; Short Rides Tip Higher %
![Payment and Tipping Economics](dashboard/charts/05_tipping_and_payment_economics.png)

* **Finding (Channel Shift):** App-dispatched **Flex Fare (`payment_type = 0`)** share jumped from **6.83%** (628,841 trips) in Q1 2024 to **17.02%** (1,766,931 trips) in Q1 2025, compressing both traditional in-cab **Credit Card** swipes (78.14% to 71.27%) and **Cash** (13.86% to 10.24%).
* **Finding (Tipping Mechanics):** Among metered credit card trips (the only channel where tips are reliably captured in TLC data), **Under \$10 base fares** average **32.99%** tip-to-base-fare (**32.37% median**) vs. **19.05%** (**21.86% median**) on **\$60+ fares**. That occurs because in-cab payment screens calculate preset tip percentages (20%/25%/30%) on the *total* bill (including fixed MTA, congestion, and improvement surcharges), inflating tip % relative to base fare on short rides.
* **Recommendation:** Keep tipping analyses strictly segmented to `payment_type = 1` (Credit Card), and track `payment_type = 0` separately in BI dashboards—treating Flex Fare trips as cash or dropping them would misclassify **17%** of 2025 volume.

---

## Data Quality, Schema Drift & Governance

Real-world TLC data requires explicit defensive engineering before analysis. All cleaning rules are audited transparently in [`sql/01_staging_and_cleaning.sql`](sql/01_staging_and_cleaning.sql) and verified by [`tests/test_data_quality.py`](tests/test_data_quality.py):

| Audit Metric / Rule | Row Count | Notes |
|---|---:|---|
| **Raw Rows Loaded (6 Monthly Parquet Files)** | **20,752,804** | Unioned via `union_by_name = TRUE` |
| **Clean Rows Retained (`fact_trips`)** | **19,580,692** | **94.35%** retention rate |
| **Total Dropped Rows** | **1,172,112** | Rows may fail multiple checks simultaneously |
| Non-positive fare or total (`<= $0`) | 679,680 | Refunds, voided meters, adjustments |
| Invalid distance (`<= 0` or `> 100 mi`) | 510,950 | Stationary tests & GPS glitches |
| Invalid trip duration (`<= 0` or `> 180 min`) | 42,651 | Unclosed shifts / zero-second records |
| Implausible average speed (`> 80 mph`) | 6,174 | Corrupted timestamps / distance spikes |
| Negative tip (`< $0`) | 690 | Reversal entries |
| Extreme fare/tip outliers (`fare > $500` or `total > $1,000`) | 267 | Caught an **\$863,380** `Dispute` meter glitch on a 1.6-mi LGA trip |
| Out-of-window pickup timestamp | 46 | Stray records outside Q1 2024 / Q1 2025 |

**Key Engineering Decisions:**
* **Schema Drift Handling:** `yellow_tripdata_2024-*.parquet` contains 19 columns, whereas `2025-*.parquet` adds `cbd_congestion_fee`. Using DuckDB's `read_parquet(..., union_by_name = TRUE)` with `COALESCE(cbd_congestion_fee, 0.0)` and a year guard prevents schema errors and accidental pre-2025 fee leakage.
* **Tip Rate Integrity:** Because cash tips are unrecorded in TLC meters (`$0.00`), `tip_pct` is calculated **only for `payment_type = 1` (Credit Card)** and set to `NULL` for all other payment types.
* **Outlier Auditing Catch:** Inspecting `top_corridors.csv` during validation uncovered a single corrupted **\$863,380.37** `Dispute` record (`LaGuardia Airport -> Astoria Park`, 1.60 mi) plus a **\$132,555.41** `No Charge` entry. Adding an upper cap (`fare_amount <= 500`, `total_amount <= 1000`, `tip_amount <= 500`) removed **267** corrupted outliers (~0.001% of rows) that otherwise distorted gross revenue by ~\$1.0M.

---

## Tech Stack & Repository Structure

* **SQL Engine:** DuckDB 2.0 (`read_parquet`, CTEs, `LAG`, `DENSE_RANK`, `ROW_NUMBER`, `MEDIAN`)
* **Python ETL & QA:** Python 3.12, `pandas`, `pyarrow`, `requests`, `pytest`
* **Visualization:** `matplotlib` (180-DPI static portfolio charts) + self-contained `Plotly.js` interactive dashboard

```text
nyc-tlc-taxi-analytics/
├── .gitignore
├── README.md
├── requirements.txt
├── sql/
│   ├── 01_staging_and_cleaning.sql   # Schema union, DQ audit table, clean fact_trips
│   ├── 02_kpi_yoy_congestion.sql     # YoY KPI summary, monthly & daily congestion trends
│   ├── 03_demand_and_pricing.sql     # Hour x DoW matrix, payment mix, fare-tier tipping
│   └── 04_zones_and_corridors.sql    # Top pickup zones, borough flows, top corridors, airports
├── scripts/
│   ├── download_data.py              # Streams official NYC TLC Parquet + Zone CSV into data/raw/
│   ├── run_pipeline.py               # Builds data/warehouse.duckdb & exports processed CSVs/JSON
│   └── build_dashboard.py            # Generates 5 PNG charts + interactive dashboard/index.html
├── tests/
│   └── test_data_quality.py          # Automated pytest assertions on DuckDB invariants & outputs
├── data/
│   ├── raw/                          # Ignored in git (~334 MB official Parquet + CSV)
│   └── processed/                    # Tracked aggregated CSVs + executive_summary.json
└── dashboard/
    ├── index.html                    # Self-contained interactive Plotly dashboard
    └── charts/                       # Static 180-DPI charts embedded in this README
```

---

## How to Reproduce Locally

### 1. Clone & Set Up Environment
**Windows (PowerShell):**
```powershell
git clone https://github.com/nahwitama10/nyc-tlc-taxi-analytics.git
cd nyc-tlc-taxi-analytics
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

**macOS / Linux:**
```bash
git clone https://github.com/nahwitama10/nyc-tlc-taxi-analytics.git
cd nyc-tlc-taxi-analytics
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

### 2. Download Data, Build DuckDB Warehouse, Test & Render Dashboard
**Windows (PowerShell):**
```powershell
.\.venv\Scripts\python.exe scripts\download_data.py
.\.venv\Scripts\python.exe scripts\run_pipeline.py
.\.venv\Scripts\python.exe -m pytest tests\test_data_quality.py -v
.\.venv\Scripts\python.exe scripts\build_dashboard.py
```

**macOS / Linux:**
```bash
.venv/bin/python scripts/download_data.py
.venv/bin/python scripts/run_pipeline.py
.venv/bin/python -m pytest tests/test_data_quality.py -v
.venv/bin/python scripts/build_dashboard.py
```

Then open `dashboard/index.html` in your browser!

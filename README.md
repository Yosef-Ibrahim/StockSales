# StockSense — Intelligent Retail Demand Forecasting & Procurement Decision Support System

> **DEPI Graduation Project** · Built on the **Corporación Favorita Grocery Sales** dataset (`125.5M+` historical records, `54` stores, `4,036` active SKUs) using **Azure Data Lake Storage Gen2**, **Azure Databricks (PySpark + Serverless)**, **LightGBM**, **FastAPI + Tabular RAG**, and **Power BI / Plotly Dash**.
>
> **Team:** Eng Fatma · Eng Yasmin · Eng Kerollos · Eng Mina · Eng Esraa and Eng Youssef Ibrahim

[![Data Window](https://img.shields.io/badge/Data_Window-2013--01--01_to_2017--08--31-0284C7)](#2-dataset--lakehouse-architecture)
[![Forecast Horizon](https://img.shields.io/badge/Forecast_Horizon-16_Days_Direct-059669)](#5-demand-forecasting-model-single-model-lightgbm)
[![Validation NWRMSLE](https://img.shields.io/badge/Validation_NWRMSLE-0.5925-059669)](#6-model-benchmark--validation-results)
[![Test Predictions](https://img.shields.io/badge/16--Day_Test_Rows-3%2C370%2C464_Scored-2563EB)](#8-16-day-test-forecast-2017-08-16--2017-08-31)
[![Promo Uplift](https://img.shields.io/badge/Model_2-LightGBM_T--Learner_Uplift-7C3AED)](#9-promotion-impact--discount-decision-model-model-2)

---

## Executive Summary (Presentation Snapshot)

Supermarkets generate millions of daily point-of-sale records yet often rely on static averages or intuition for inventory replenishment and promotion planning — causing **overstocking/spoilage on perishable goods** and **stockouts during paydays and promotional campaigns**.

**StockSense** turns raw transaction history into an end-to-end **Intelligent Decision Support System**:

| Metric / Deliverable | Result | Business Impact |
|---|---|---|
| **Raw Data Processed** | `125,497,040` rows (`~5 GB` CSV) → `135,699,744` Gold training rows | Full Medallion Lakehouse (`Bronze → Silver → Gold`) on Azure Databricks |
| **Forecasting Architecture** | Single **Direct Multi-Horizon LightGBM** (`horizon` `1..16`, `76` features) | Predicts all 16 future days simultaneously with zero recursive error compounding |
| **Validation NWRMSLE** | **`0.5925`** vs. `0.6840` best baseline (`rolling_mean_14`) | **13.4% error reduction** overall; beats naive baselines on **all 16 horizons** |
| **Unit Error (WAPE)** | **`53.14%`** vs. `62.14%` (`rolling_mean_7`) | **−9.0 percentage points** reduction in daily SKU-level unit error |
| **Volume Calibration** | Leak-free `×1.2712` / `×1.2904` multiplier → **`-6.18%` Bias** (from `-26.20%`) | Eliminates `expm1(log1p)` geometric-mean under-ordering for procurement |
| **16-Day Test Forecast** | **`3,370,464`** scored rows (`2017-08-16` → `2017-08-31`), **`12.94M`** calibrated units | Ready for Power BI dashboards, safety-stock planning & RAG queries |
| **Promotion Impact (Model 2)** | **LightGBM T-Learner** (`Control` RMSLE **`0.5935`**, `Treated` **`0.6597`**) | Monotonic uplift lift (`+2.63` → `+16.58` units across Q0–Q4); separates gain vs. loss |
| **Discount Decision Engine** | **`174,685`** pairs scored at `20%` discount (`35%` margin): **`42,224` Gain / `68,474` Loss** | Flags unprofitable discounts & isolates `63,987` low-baseline SKUs in Gold |

---

## Table of Contents

0. [Presentation Decks](#0-presentation-decks)
1. [Problem Statement & Project Scope](#1-problem-statement--project-scope)
2. [Dataset & Lakehouse Architecture](#2-dataset--lakehouse-architecture)
3. [Data Engineering Pipeline (Bronze → Silver → Gold)](#3-data-engineering-pipeline-bronze--silver--gold)
4. [Feature Engineering & Signal Design](#4-feature-engineering--signal-design)
5. [Demand Forecasting Model (Single-Model LightGBM)](#5-demand-forecasting-model-single-model-lightgbm)
6. [Model Benchmark & Validation Results](#6-model-benchmark--validation-results)
7. [Feature Importance & Demand Drivers](#7-feature-importance--demand-drivers)
8. [16-Day Test Forecast (2017-08-16 → 2017-08-31)](#8-16-day-test-forecast-2017-08-16--2017-08-31)
9. [Promotion Impact & Discount Decision Model (Model 2)](#9-promotion-impact--discount-decision-model-model-2)
10. [Honest Limitations & Future Work](#10-honest-limitations--future-work)
11. [Decision Support Platform (Dashboard, API & RAG)](#11-decision-support-platform-dashboard-api--rag)
12. [Repository Map & How to Reproduce](#12-repository-map--how-to-reproduce)

---

## 0. Presentation Decks

Three decks ship at the repository root. They are **generated, not hand-edited** — a changed number or a reworded sentence means editing `build_presentation.py` and rebuilding.

| File | Slides | What it covers |
|---|---|---|
| **`StockSense_EcoScan_Deck.pptx`** | `37` | The whole graduation story in one file. **Part one (1–28) — StockSense from the merchant's side:** the shelf, the order, the discount. **Part two (29–37) — EcoScan from the shopper's side:** the aisle, the pack, the habit. |
| `StockSense_Project_Deck.pptx` | `29` | StockSense on its own, with its own closing slide. |
| `EcoScan_Deck.pptx` | `7` | EcoScan on its own, as the companion project. |

### What is inside every slide

- **A painted background, unique per slide** — mesh gradients, cartographic contours, orbit rings, a perspective grid, a bar silhouette, layered area waves, a halftone field, a node graph, a spiral, soft light beams or a colour mosaic, all drawn in the project palette (`#07101F` base, mint `#35E0A1`, amber `#FFC53D`, pink `#FF5D8F`, blue `#2E8BFF`).
- **A looping ambient layer** — the background drifts slowly, two soft glow orbs float in opposite directions and a thin ring rotates 360°; the entrance animations on top are ordinary click groups.
- **A PowerPoint 2010/2013 preset transition** per slide (Prestige, Fracture, Conveyor, Gallery, Reveal, Prism, Flip, Switch, Doors, Window, Peel Off, Page Curl, Origami, Wind, Fly Through, Warp, Ripple …) at `1.2–1.8 s`, each slide different.
- **Speaker notes** on every slide, citing the README section or notebook output behind each number.

> Transitions and animations only play in **Slide Show → From Beginning** (`F5`), never in editing view. PowerPoint 2016+ recommended; 2010+ required for the newer transitions.

### Rebuilding the decks

```bash
python build_presentation.py
```

| File | Role |
|---|---|
| `build_presentation.py` | Slide layout, copy, speaker notes and the matplotlib chart variants for all `37 / 29 / 7` slides. Writes the three `.pptx` files into the repo root. |
| `deck_art.py` | One generative painting per slide plus the glow-orb and ring PNGs, written to `assets/deck_bg/`. |
| `assets/deck_ss/` | Chart images (benchmark, per-horizon, feature gain, uplift, decision donut, funnel) regenerated on every build. |

Both asset folders are build output and are git-ignored; the decks embed the images, so a clone only needs the two scripts to reproduce them.

---

## 1. Problem Statement & Project Scope

### Challenges Addressed
- **Demand Uncertainty:** Multi-store grocery demand fluctuates sharply by store location, item perishability, day of week, Ecuadorian paydays (15th & month-end), local/regional/national holidays, and promotions.
- **Zero-Inflated & Sparse Sales:** `39.8%` of daily active `(store, item)` combinations sell `0` units on a given day, while fast-moving items spike heavily — breaking simple moving averages.
- **Cold-Start & Scale:** Scoring `54 stores × 3,901 items × 16 days = 3,370,464` future records requires distributed Spark preprocessing paired with memory-efficient gradient boosting.

### StockSense Core Pillars
1. **16-Day Demand Forecasting Model *(Completed & Evaluated in Gold)*** — Direct Multi-Horizon LightGBM predicting daily `unit_sales` per `(store_nbr, item_nbr)` with Favorita perishable weighting (`1.25×`).
2. **Promotion Impact & Discount Decision Model *(Completed & Evaluated in Gold)*** — LightGBM **T-Learner** (`promotion_impact_training.ipynb`) estimating counterfactual promo demand uplift + revenue/profit break-even decisions (`src/stocksense/inventory/`, `src/stocksense/models/promo_impact/`).
3. **AI Procurement Assistant (RAG + Text-to-SQL)** — Natural-language Q&A backed by a PDF knowledge base + DuckDB warehouse (`src/stocksense/rag/`).
4. **Interactive Analytics & BI** — Power BI semantic model + 4-page Plotly/Dash analytical dashboard (`dashboard/`).

---

## 2. Dataset & Lakehouse Architecture

**Source Dataset:** Kaggle *Corporación Favorita Grocery Sales Forecasting* (Ecuador, `2013-01-01` → `2017-08-31`).

| Bronze File | Size | Rows | Grain & Key Columns | Role in Pipeline |
|---|---:|---:|---|---|
| `train.csv` | `~4.99 GB` | `125,497,040` | `(id, date, store_nbr, item_nbr, unit_sales, onpromotion)` | Historical sales & promotions (`2013-01-01 .. 2017-08-15`) |
| `test.csv` | `~126 MB` | `3,370,464` | `(id, date, store_nbr, item_nbr, onpromotion)` | 16-day forecast target grid (`2017-08-16 .. 2017-08-31`) |
| `items.csv` | `102 KB` | `4,100` | `(item_nbr, family, class, perishable)` | Product hierarchy & `1.25×` NWRMSLE perishable flag |
| `stores.csv` | `1.4 KB` | `54` | `(store_nbr, city, state, type, cluster)` | Store location, format (`A–E`), and holiday join keys |
| `transactions.csv` | `1.55 MB` | `83,488` | `(date, store_nbr, transactions)` | Daily store foot-traffic receipts (`train` window only) |
| `oil.csv` | `20.6 KB` | `1,218` | `(date, dcoilwtico)` | Daily WTI oil price (macro indicator for Ecuador) |
| `holidays_events.csv` | `22.3 KB` | `350` | `(date, type, locale, locale_name, transferred)` | National, regional & local calendar events |

### End-to-End Architecture

```mermaid
flowchart LR
    B["Bronze Layer<br/>ADLS Gen2 CSVs<br/>(125.5M Train / 3.37M Test)"] --> S1["Silver Cleaned<br/>Profiling + Oil Fill<br/>(Data Preprocessing)"]
    S1 --> S2["Silver Integrated<br/>Items, Stores, Holidays,<br/>Oil & Transactions"]
    S2 --> G1["Gold Forecast Features<br/>Dense 66.3M Grid -> 135.7M Train<br/>52 Origins x 16 Horizons"]
    G1 --> ML["Databricks Training<br/>Single Direct LightGBM<br/>(76 Features, log1p + Weights)"]
    ML --> G2["Gold Predictions<br/>Validation (2.78M) + Test (3.37M)<br/>Raw & Calibrated + Model"]
    G2 --> BI["Power BI / Plotly Dash<br/>& AI RAG Assistant"]
```

---

## 3. Data Engineering Pipeline (Bronze → Silver → Gold)

All data engineering runs in **PySpark on Azure Databricks (Spark Connect, Python 3.12)** with ADLS Gen2 (`abfss://`) Parquet storage:

1. **`Data Preprocessing.ipynb` (`Bronze → Silver Cleaned`):**
   - Profiled `125,497,040` training rows (`unit_sales` mean `8.55`, p25/p50/p75/p95/p99 = `2 / 4 / 9 / 29 / 71`; `7,795` return rows `< 0` = `0.006%`; `0` explicit zero-sales rows in raw CSV; `17.26%` null `onpromotion` concentrated in early 2013).
   - Verified `0` orphan stores or items via left-anti joins and `0` duplicate keys in `train` (`125.5M`) and `test` (`3.37M`).
   - Imputed `43/1,218` missing WTI oil prices using chronological forward-fill followed by backward-fill (`0` nulls remaining).
2. **`Data Integation.ipynb` (`Silver Cleaned → Silver Integrated`):**
   - Broadcast-joined `items`, `stores`, `oil`, and `transactions` onto both `train` and `test`.
   - Engineered calendar features (`year`, `quarter`, `month`, `day`, `day_of_week`, `week_of_year`, `is_weekend`).
   - Built **locale-aware holiday flags**: matched `Local → stores.city`, `Regional → stores.state`, `National → all stores`, **excluding `transferred = True`** dates so moved holidays are not mislabeled.
3. **`Prepared Data(Machine) (1).ipynb` (Initial Feature Exploration & Correlation Screen):**
   - Validated backward-only rolling/lag window alignment and screened linear Pearson correlations on a `1%` sample (`~1.25M` rows): `rolling_mean_14 (r = 0.6815)`, `rolling_mean_7 (0.6527)`, `lag_7 (0.5259)`, `lag_1 (0.5187)`, `lag_14 (0.5106)`, `transactions_lag_7 (0.1595)`, `perishable (0.0643)`, `onpromotion (0.0598)`.
4. **`Demand Forcasting Data.ipynb` (`Silver Integrated → Gold Direct Multi-Horizon`):**
   - **Sales Densification (`2016-07-05 .. 2017-08-15`):** Expanded `174,685` active `(store_nbr, item_nbr)` pairs from their first sale date through `2017-08-15`, turning `41,429,084` recorded sales rows + `24,857,923` implicit zero-sales days into **`66,287,007` dense daily rows** (`0` duplicate keys).
   - **Direct Multi-Horizon Framing (`origin_date × horizon 1..16`):**
     - **Gold `Training/`:** `52` weekly Tuesday origins (`2016-08-02 .. 2017-07-25`) × `16` horizons = **`135,699,744` rows × `64` columns** (`51,312,527` zero-target rows included; negative returns clipped to `0.0`).
     - **Gold `Testing/`:** `origin_date = 2017-08-15` × `16` horizons (`2017-08-16 .. 2017-08-31`) = **`2,794,960` rows × `63` columns**.
   - **Leakage Removal:** Dropped `target_promotion_missing`, `future_promo_missing_days_16`, and `origin_promotion_missing` before writing Gold Parquet tables.

---

## 4. Feature Engineering & Signal Design

The training pipeline consumes the Gold tables, broadcast-joins missing static metadata (`family`, `class`, `perishable`, `type`, `cluster` from Silver), and constructs **76 leak-free features** (`8` categorical + `68` numeric/binary):

| Feature Group | Features Included | Role |
|---|---|---|
| **Forecast Horizon** | `horizon` (`1..16`, categorical) | Lets a single model specialize splits per day-ahead (`+1d` to `+16d`) |
| **Origin-Anchored Sales History** | `lag_1/7/14/28`, `rolling_mean_7/14/28`, `rolling_max_7/14`, `rolling_std_7/14` | Captures item velocity, peaks, and demand volatility before `origin_date` |
| **Engineered Velocity & Trend** | `log_rm_7/14/28`, `trend_7_28`, `trend_7_14`, `cv_14`, `lag_1_to_rm7`, `item_avg_rm28`, `store_family_avg_rm28` | Stabilizes skewed demand, detects momentum shifts, and shares cross-store item popularity |
| **Store & Product Hierarchy** | `store_nbr`, `city`, `state`, `type`, `cluster`, `family`, `class`, `perishable` | Encodes regional/store format differences & SKU category effects (`item_nbr` excluded from splits to prevent ID memorization) |
| **Calendar & DoW Seasonality** | `day_of_week`, `day_of_month`, `month`, `quarter`, `year`, `day_of_year`, `is_weekend`, `is_month_start/end`, `is_payday`, `store_dow_ratio`, `family_dow_ratio` | Leak-free `(store × weekday)` and `(family × weekday)` multipliers fit strictly on training rows |
| **Promotions** | `target_onpromotion`, `future_promo_days_16`, `promo_count_7/14/28`, `days_since_last_promo` | Past promo cadence at origin + scheduled target-day promotion |
| **Holidays & Events** | `holiday_event_count`, `has_holiday`, `has_national/regional/local_holiday`, `has_event/additional/transfer/bridge/work_day`, `is_transferred`, `is_christmas`, `is_new_year`, `days_since_last_holiday`, `days_to_next_holiday` | Captures pre-holiday stocking spikes and post-holiday dips |
| **Store Traffic & Oil Macro** | `transactions_lag_1/7/14/28`, `transactions_mean_7/14/28`, `oil_price_lag_1/7/14/28`, `oil_price_mean_7/14/28` | Origin-anchored store foot traffic and macro oil levels |

---

## 5. Demand Forecasting Model (Single-Model LightGBM)

Instead of training 16 separate models or compounding errors via recursive 1-step forecasting, `Demand Forecasting Training.ipynb` trains **one unified Direct Multi-Horizon LightGBM model** on Azure Databricks Serverless (`Environment v6`, executed in `demand_forecasting_training (2).ipynb`):

- **Objective & Metric Alignment:** Trains on `y = log1p(clip(unit_sales, 0, ∞))` with `objective = "regression"` (`RMSE`) and sample weights **`w = 1.0 + 0.25 × perishable`**, directly optimizing Favorita's **NWRMSLE** (Normalized Weighted Root Mean Squared Logarithmic Error).
- **Leakage-Free Temporal Embargo:**
  - **Validation Training:** `10` recent non-overlapping Tuesday origins (`2017-05-02` → `2017-07-04`), deterministic `18%` row sampling across 100% of store-item pairs = **`4,963,291` rows** (`38.9%` zeros).
  - **2-Week Embargo Gap:** Origins `2017-07-11` and `2017-07-18` are **excluded** during validation training because their 16-day targets overlap with the validation window.
  - **Validation Window:** **All `2,783,984` rows** at `origin_date = 2017-07-25` (`target_date` `2017-07-26` → `2017-08-10`, `39.8%` zeros).
  - **Final Refit:** Retrained for `448` rounds (`1.05 × best_iteration`) on the `10` freshest origins (`2017-05-23` → `2017-07-25`) before scoring August test dates.
- **Dual Output Strategy (Accuracy vs. Procurement Volume):**
  1. `predicted_unit_sales` (`expm1(ŷ)`): **NWRMSLE-optimal** point forecast (`0.5925`), minimizing log error across skewed SKUs.
  2. `predicted_unit_sales_calibrated` (`× 1.2712` val / `× 1.2904` refit): Multiplied by a leak-free factor computed strictly on a `200k` training sample to correct `expm1(E[log1p(y)])` geometric-mean under-prediction bias (`-26.20%` → `-6.18%`) for real procurement ordering.
- **Serverless Memory Optimization:** Spark-side `float32`/`short`/`byte` downcasting, in-place Pandas conversion, `dtr.construct()` + freeing raw training arrays prior to boosting, and `500k`-row numeric chunked Arrow exports (`~10.47 min` validation training, `0` OOM errors).

---

## 6. Model Benchmark & Validation Results

Evaluated across **all `2,783,984` rows** in the held-out 16-day validation window (`2017-07-26` → `2017-08-10`):

| Model | NWRMSLE ↓ | MAE ↓ | WAPE ↓ | Volume Bias | Notes |
|---|---:|---:|---:|---:|---|
| Zeros Baseline | `1.4909` | `4.913` | `100.00%` | `-100.00%` | Predict `0` for every SKU |
| Seasonal Naive (`lag_7`) | `0.8504` | `3.617` | `73.62%` | — | Same day 1 week before origin |
| Moving Average (`rolling_mean_7`) | `0.6926` | `3.053` | `62.14%` | `-4.01%` | 7-day pre-origin average |
| Moving Average (`rolling_mean_28`) | `0.6909` | `3.014` | `61.34%` | — | 28-day pre-origin average |
| Moving Average (`rolling_mean_14`) | `0.6840` | `3.008` | `61.23%` | — | Best naive baseline |
| **LightGBM (`predicted_unit_sales`)** | **`0.5925`** | **`2.611`** | **`53.14%`** | `-26.20%` | **Best NWRMSLE (`-13.4%` vs `rolling_mean_14`)** |
| **LightGBM (`Calibrated ×1.2712`)** | `0.6061` | `2.647` | `53.88%` | **`-6.18%`** | **Best for inventory/order volume planning** |

![Model Benchmark Comparison](docs/figures/model_benchmark_comparison.png)

### Per-Horizon Breakdown (Days 1–16)

LightGBM outperforms the naive `rolling_mean_7` baseline at **every single horizon from Day +1 through Day +16**:

| Horizon | Target Date | LightGBM NWRMSLE | Naive (`rm_7`) NWRMSLE | LightGBM MAE | Raw WAPE % | Calibrated WAPE % | Calibrated Bias % |
|---:|---|---:|---:|---:|---:|---:|---:|
| **+1** | `2017-07-26` (Wed) | **0.5392** | 0.6538 | 2.129 | 50.03% | 53.16% | +1.95% |
| **+2** | `2017-07-27` (Thu) | **0.5640** | 0.6985 | 2.161 | 57.00% | 58.04% | -9.71% |
| **+3** | `2017-07-28` (Fri) | **0.5791** | 0.6680 | 2.614 | 54.49% | 54.87% | -11.16% |
| **+4** | `2017-07-29` (Sat) | **0.5898** | 0.6509 | 3.005 | 50.70% | 51.07% | -6.82% |
| **+5** | `2017-07-30` (Sun) | **0.5908** | 0.6710 | 3.210 | 49.75% | 50.70% | -3.41% |
| **+6** | `2017-07-31` (Mon) | **0.5956** | 0.6658 | 2.730 | 53.72% | 52.00% | -12.47% |
| **+7** | `2017-08-01` (Tue) | **0.6122** | 0.6801 | 3.099 | 54.66% | 51.69% | -17.53% |
| **+8** | `2017-08-02` (Wed) | **0.5948** | 0.6771 | 2.939 | 53.10% | 51.33% | -13.08% |
| **+9** | `2017-08-03` (Thu) | **0.5969** | 0.7137 | 2.322 | 55.62% | 56.94% | -5.18% |
| **+10** | `2017-08-04` (Fri) | **0.5984** | 0.7039 | 2.559 | 53.91% | 56.85% | -1.04% |
| **+11** | `2017-08-05` (Sat) | **0.6076** | 0.6892 | 2.762 | 49.91% | 53.17% | +3.95% |
| **+12** | `2017-08-06` (Sun) | **0.6165** | 0.7108 | 2.971 | 49.41% | 51.59% | +2.57% |
| **+13** | `2017-08-07` (Mon) | **0.6075** | 0.7098 | 2.481 | 54.26% | 55.23% | -4.68% |
| **+14** | `2017-08-08` (Tue) | **0.5955** | 0.7226 | 2.289 | 55.65% | 56.45% | -6.98% |
| **+15** | `2017-08-09` (Wed) | **0.5841** | 0.7183 | 2.263 | 53.76% | 55.62% | -3.89% |
| **+16** | `2017-08-10` (Thu) | **0.6037** | 0.7410 | 2.238 | 59.94% | 59.98% | -13.47% |

![Validation NWRMSLE by Horizon and Daily Sales](docs/figures/validation_nwrmsle_and_daily_sales.png)

---

## 7. Feature Importance & Demand Drivers

Top 15 features by total split gain (`early stopping @ iteration 427`):

![LightGBM Top 15 Features by Split Gain](docs/figures/feature_importance_top15.png)

<details>
<summary>Exact Split Gain Values (Top 15 Features)</summary>

| Rank | Feature | Feature Group | Total Split Gain |
|---:|---|---|---:|
| 1 | `rolling_mean_14` | Sales History | `9,764,489` |
| 2 | `rolling_mean_28` | Sales History | `8,146,059` |
| 3 | `log_rm_28` | Engineered Signals | `2,666,272` |
| 4 | `log_rm_7` | Engineered Signals | `2,370,897` |
| 5 | `rolling_mean_7` | Sales History | `1,925,901` |
| 6 | `log_rm_14` | Engineered Signals | `1,147,277` |
| 7 | `target_onpromotion` | Promotions | `913,595` |
| 8 | `class` | Item / Store Metadata | `590,986` |
| 9 | `store_dow_ratio` | Engineered Signals | `552,140` |
| 10 | `future_promo_days_16` | Promotions | `159,785` |
| 11 | `promo_count_7` | Promotions | `158,415` |
| 12 | `promo_count_28` | Promotions | `150,114` |
| 13 | `cv_14` | Engineered Signals | `144,601` |
| 14 | `store_nbr` | Item / Store Metadata | `141,376` |
| 15 | `promo_count_14` | Promotions | `130,841` |

</details>

**Key Takeaway:** Engineered signals (`log_rm_*`, `store_dow_ratio`, `cv_14`) and promotion features (`target_onpromotion`, `future_promo_days_16`, `promo_count_*`) drive substantial nonlinear lift beyond raw moving averages — `store_dow_ratio` alone delivers **3.9× more gain** than raw `store_nbr`.

---

## 8. 16-Day Test Forecast (`2017-08-16` → `2017-08-31`)

After refitting on the 10 freshest origins (`2017-05-23` → `2017-07-25`), the model scored **all `3,370,464` rows** of `silver/data_cleaned/test/`:

- **Active Gold Pairs (`2,794,960` rows in `test_predictions/`):** `174,685` historically active `(store, item)` pairs × 16 days (`166,213` pairs / `2,659,408` rows match `test.csv` directly).
- **Cold-Start Handling (`711,056` rows = `21.10%`):** `44,441` `(store, item)` pairs in Favorita's full `54 × 3,901` test Cartesian grid had zero recorded sales across `2013-01-01 .. 2017-08-15`. In `test_submission_predictions/`, these are explicitly tagged `is_cold_start = 1` and assigned `0.0` to prevent false restock alerts on unstocked items.
- **Forecasted 16-Day Volume:**
  - **NWRMSLE-Optimal Total (`predicted_unit_sales`):** `10,024,694.9` units (`0` nulls, min `0.0`)
  - **Calibrated Total (`predicted_unit_sales_calibrated`, `×1.2904`):** **`12,935,814.0` units** — closely matching the mid-August retail run-rate (`13.68M` actuals across the prior 16-day validation window with `rolling_mean_7` ~7.2% softer entering August 15).

![Validation Actuals vs 16-Day Test Forecast](docs/figures/test_16day_forecast.png)

### Gold Outputs Persisted to ADLS Gen2

All downstream outputs live under `abfss://gold@stocksensestorge.dfs.core.windows.net/Demand Forecasting Predictions/`:

| Artifact Path | Contents | Primary Consumer |
|---|---|---|
| `validation_predictions/` | `2,783,984` rows with actuals, raw & calibrated forecasts, item/store attributes | Model evaluation & error analysis |
| `metrics_summary/` | 16-row per-horizon scorecard (`NWRMSLE`, `MAE`, `WAPE_%`, `Bias_%`, `naive_nwrmsle`) | Power BI Model Performance page |
| `test_predictions/` | `2,794,960` active test forecasts enriched with item & store dimensions | Power BI Demand Forecast pages |
| `test_submission_predictions/` | Full `3,370,464` `test.csv` IDs with `is_cold_start` flag & zero-fallback | Submission & full-catalog procurement |
| `model_parquet/` | Serialized LightGBM booster (`model_txt`, reloadable via `lgb.Booster(model_str=...)`) | FastAPI / Azure ML inference |

---

## 9. Promotion Impact & Discount Decision Model (Model 2)

While **Model 1** predicts expected future demand for inventory replenishment, **Model 2** (`promotion_impact_training.ipynb`) answers the commercial pricing question: *"If we run a promotion / discount (e.g. `20%`) on a specific `(store_nbr, item_nbr)`, will demand increase enough to gain or lose revenue and net profit?"*

### Two-Layer Architecture

1. **Counterfactual ML Layer — LightGBM T-Learner (`59` features):**
   Consumes `Gold/Demand Forecasting Data/Training/` (dropping `future_promo_days_16` to avoid simulation conflicts; `4` categoricals `store_nbr`, `item_nbr`, `city`, `state` + `55` numeric/binary features) with a **3-week temporal embargo** (`train`: `2017-01-31` → `2017-06-13`; `val`: `>= 2017-07-04`, `1,112,274` rows):
   - **`model_control` (`target_onpromotion == False`):** Trained on `2,494,650` sampled non-promo rows to predict baseline sales $\hat{Q}_0$. Best Validation **RMSLE = `0.5935`** (Train `0.5940`, early stopping @ `102`).
   - **`model_treated` (`target_onpromotion == True`):** Trained on `1,559,260` sampled promo rows to predict promotional sales $\hat{Q}_1$. Best Validation **RMSLE = `0.6597`** (Train `0.5704`, early stopping @ `81`).
   - **Demand Uplift %:** $\text{Uplift} = (\hat{Q}_1 - \hat{Q}_0) / \hat{Q}_0$.

2. **Financial Decision Layer (Revenue & Net Profit Simulation):**
   Because the historical Favorita dataset contains binary `onpromotion` (`True`/`False`) without historical `unit_price`, `cost`, or `discount_pct`, the decision engine evaluates any user-chosen discount $d$ and baseline gross margin $m$ on top of the ML-predicted demand uplift $u$:
   - **Revenue Change %:** $\big((1 + u)(1 - d) - 1\big) \times 100$ *(price cancels out; at $d = 20\%$, break-even requires $> +25\%$ uplift)*.
   - **Net Profit Change %:** $\big((1 + u)(1 - d / m) - 1\big) \times 100$ *(at $d = 20\%$ and $m = 35\%$, break-even requires $> +133.3\%$ uplift)*.

### Validation Uplift Check (Monotonicity Across Quintiles)

Grouping the `1,112,274` validation rows by predicted uplift quantile (`0` = lowest, `4` = highest) confirms that the T-Learner cleanly separates low-response from high-response cases:

| Predicted Uplift Quantile | No Promo (Actual Avg) | With Promo (Actual Avg) | Actual Observed Diff |
|---:|---:|---:|---:|
| **0 (Lowest)** | `1.67` | `4.30` | **`+2.63`** |
| **1** | `1.36` | `4.77` | **`+3.42`** |
| **2** | `1.70` | `6.52` | **`+4.82`** |
| **3** | `3.22` | `9.97` | **`+6.75`** |
| **4 (Highest)** | `12.88` | `29.46` | **`+16.58`** |

### 16-Day Test Recommendations & Gold Artifacts

Scoring all **`174,685`** active `(store_nbr, item_nbr)` pairs across the 16-day `Gold/Testing/` horizon (`20%` discount, `35%` assumed baseline gross margin):

| Recommendation Category | Store-Item Pairs | Meaning |
|---|---:|---|
| **`Promote (Profit Gain)`** | **`42,224`** | Uplift outweighs the `20%` margin cut — net profit increases |
| **`Do Not Discount (Profit Loss)`** | **`68,474`** | Sales/revenue may rise, but net profit drops after discounting |
| **`Low Baseline (<10 units)`** | **`63,987`** | Inactive/slow-moving SKUs excluded from % uplift ranking |

- **Gold Model Artifacts:** `abfss://gold@stocksensestorge.dfs.core.windows.net/Promo_Uplift_Model/artifacts_parquet/` (serialized `model_control_str`, `model_treated_str`, and category maps `maps_json`).
- **Gold Recommendations Table:** `abfss://gold@stocksensestorge.dfs.core.windows.net/Promo_Uplift_Model/Testing_Recommendations/` (`pred_units_no_promo`, `pred_units_with_promo`, `extra_units`, `demand_uplift_pct`, `revenue_change_at_20pct_discount`, `profit_change_at_20pct_discount`, `recommendation`).

---

## 10. Honest Limitations & Future Work

1. **Historical `onpromotion` Selection Bias:** In Favorita `train.csv`, rows exist only when `unit_sales != 0`, so zero-sales densified rows received `target_onpromotion = False` in `Training/` and `Validation`. In `test.csv`, `onpromotion` is recorded for all rows (`5.89%` `True`), including rows that may ultimately sell `0`. Future iteration: run a promo-ablation benchmark and forward-fill multi-day promotion windows onto densified zero-sales rows.
2. **Cold-Start Assumption (`21.10%` of Test):** Assigning `0.0` is safe when a store does not carry an item, but brand-new items launched nationwide just before `2017-08-16` could benefit from an `item_avg_rm28` / `store_family_avg_rm28` fallback.
3. **Post-Payday Spike (Day +7):** Horizon 7 (`2017-08-01`) showed the highest calibrated under-prediction (`-17.53%` bias) right after July 31 month-end payday; adding a continuous `days_since_payday` feature is a high-value improvement.
4. **Multi-Origin Validation & Same-Weekday Lags:** Adding `lag_7/14/21/28` aligned to the *target* weekday (rather than `origin_date`) and averaging validation across 2–3 origins would further harden generalization.
5. **Binary `onpromotion` & Selection Bias (Model 2):** Because Favorita lacks historical `unit_price`, `cost`, and `discount_pct`, Model 2 estimates average binary promotion uplift (`True` vs. `False`) and leaves discount % / margin simulation to the financial decision layer; historical promo selection bias can also inflate T-Learner estimates on sparse SKUs (mitigated via the `<10` unit baseline guard and profit-margin hurdle).

---

## 11. Decision Support Platform (Dashboard, API & RAG)

Beyond the Databricks forecasting pipeline, this repository integrates the decision-support application layer:

- **FastAPI Service & Model Gateway (`app/api/main.py`):** Serves the StockSense web interface (`/`), reference catalog endpoints (`/api/reference`, `/api/items/{item_nbr}`), model endpoints (`/api/forecast`, `/api/promo-impact`, `/api/procurement`), and `/api/ask`.
- **AI Procurement Assistant (`src/stocksense/rag/`):** `ProcureAssistant` combines input guardrails, BM25 retrieval over `docs/knowledge_base/StockSense_Knowledge_Base.pdf`, and DuckDB `TextToSQL` queries (`gemini` LLM or offline extractive fallback).
- **Analytics & BI (`dashboard/`):**
  - Power BI build guide, star-schema data model, and DAX measures (`dashboard/PAGE_LAYOUT_GUIDE.md`, `dashboard/dax_measures.md`, `dashboard/data_model.md`).
  - Interactive 4-page **Plotly / Dash** analytical app (`dashboard/plotly_app/app.py`) with PDF report export (`dashboard/StockSense_Dashboard_Plotly.pdf`).

---

## 12. Repository Map & How to Reproduce

```text
DEPI-Graduation-Project/
├── README.md                              # Project documentation & ML results (this file)
├── StockSense_EcoScan_Deck.pptx           # 37 slides: StockSense (merchant side) + EcoScan (shopper side)
├── StockSense_Project_Deck.pptx           # 29 slides: StockSense deck on its own
├── EcoScan_Deck.pptx                      # 7 slides: EcoScan companion deck
├── build_presentation.py                  # generates all three decks (layout, copy, notes)
├── deck_art.py                            # generative slide backgrounds + glow/ring layers
├── Data Preprocessing.ipynb               # Notebook 1: Bronze -> Silver cleaned (125.5M rows + oil fill)
├── Data Integation.ipynb                  # Notebook 2: Joins + calendar + locale-aware holidays
├── Prepared Data(Machine) (1).ipynb       # Notebook 3: Initial lags/rolling & Pearson correlation screen
├── demand_forecasting_training.ipynb      # Model 1: Single Direct Multi-Horizon LightGBM (16-day forecast)
├── promotion_impact_training.ipynb        # Model 2: LightGBM T-Learner promo uplift & discount decision engine
├── docs/
│   ├── figures/                           # Benchmark, per-horizon, feature gain & 16-day forecast PNGs
│   └── knowledge_base/                    # StockSense_Knowledge_Base.pdf for RAG
├── app/                                   # FastAPI backend & web UI
├── src/stocksense/                         # Python package: data, features, inventory, models, rag, utils
├── dashboard/                             # Power BI model/DAX guides + Plotly/Dash app
└── tests/                                 # Unit & contract tests
```

### Reproducing the Forecasting Pipeline (Azure Databricks)
1. Upload the 8 Favorita CSVs to ADLS Gen2 `bronze/`.
2. Run **`Data Preprocessing.ipynb`** → writes `silver/data_cleaned/`.
3. Run **`Data Integation.ipynb`** → writes `silver/data_integrated/`.
4. Run **`Demand Forcasting Data.ipynb`** *(Gold Feature Engineering)* → writes `135.7M` training rows and `2.79M` test rows to `gold/Demand Forecasting Data/`.
5. Run **`Demand Forecasting Training.ipynb`** *(executed output saved in `demand_forecasting_training (2).ipynb`)* on Databricks Serverless (`Environment v6`) → trains the Single Direct Multi-Horizon LightGBM model and exports all validation metrics, test forecasts, and serialized model artifacts to `gold/Demand Forecasting Predictions/`.
6. Run **`promotion_impact_training.ipynb`** on Azure Databricks → trains the LightGBM T-Learner (`Control` & `Treated`), generates learning/uplift/sensitivity diagnostics, and exports serialized models + 16-day discount recommendations to `gold/Promo_Uplift_Model/`.
7. Run the local web app & dashboard (optional):
   ```bash
   python -m uvicorn app.api.main:app --reload --port 8000
   python dashboard/plotly_app/app.py
   ```

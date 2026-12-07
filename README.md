# StockSense — Data Pipeline Documentation

**Domain:** grocery sales forecasting (Corporación Favorita, Ecuador)
**Data window:** 2013-01-01 → 2017-08-31
**Stack:** Azure Data Lake Storage Gen2 + Databricks (PySpark / Spark Connect)
**Current stage:** Bronze → Silver complete · Feature Engineering complete · Feature Selection started (relevance only)

This document records **what the three notebooks actually do, why each decision was made, and what is still missing**.
Every claim below was checked against the notebook cells **and** the HTML result tables stored inside the `.ipynb`
files, so the numbers quoted here are the numbers the notebooks produced.

---

## Table of contents

1. [Repository status](#1-repository-status)
2. [Original data source (file by file)](#2-original-data-source-file-by-file)
3. [Storage / runtime layout](#3-storage--runtime-layout)
4. [Notebook 1 — `Data Preprocessing.ipynb`](#4-notebook-1--data-preprocessingipynb)
5. [Notebook 2 — `Data Integation.ipynb`](#5-notebook-2--data-integationipynb)
6. [Notebook 3 — `Prepared Data(Machine) (1).ipynb`](#6-notebook-3--prepared-datamachine-1ipynb)
7. [Progress review against the checklist](#7-progress-review-against-the-checklist)
8. [Known issues / technical debt](#8-known-issues--technical-debt)
9. [Next Steps (prioritised)](#9-next-steps-prioritised)
10. [How to reproduce](#10-how-to-reproduce)

---

## 1. Repository status

`main` now contains only the working data assets:

```
README.md
Data Preprocessing.ipynb
Data Integation.ipynb
Prepared Data(Machine) (1).ipynb
```

The previous EcoScan MVP (Express backend, Expo app, product PDFs, roadmap docs and agent guides) was moved
**as-is** to the branch `archive/ecoscan-legacy` and is frozen there. Nothing in that branch should be edited.

The three notebooks form one sequential pipeline and must be run in this order:

```
bronze CSVs
   │  Data Preprocessing.ipynb      (profile + oil imputation)
   ▼
silver/data_cleaned/{train,items,stores,transactions,oil,holidays}
   │  Data Integation.ipynb         (joins + calendar + holiday flags + oil + transactions)
   ▼
silver/data_integrated/sales_integrated
   │  Prepared Data(Machine) (1).ipynb   (lags + rolling stats + relevance analysis)
   ▼
feature table  ✗ no gold write, ✗ no split, ✗ no model
```

---

## 2. Original data source (file by file)

**Source:** Google Drive folder **“Machine Learning Project” → “Data” → `favorita-grocery-sales-forecasting1.zip`**
This is the Kaggle competition dataset *Corporación Favorita Grocery Sales Forecasting* (Ecuador, 54 stores,
2013-01-01 → 2017-08-31). The zip was extracted into the `bronze` container of the storage account, and the
notebooks read it from there (`abfss://bronze@machinestorge.dfs.core.windows.net/`).

The cell that lists the bronze container (Preprocessing, cell 1) returned **8 files**:

| File | Size in bronze | Rows reported by the notebooks | What it represents | Used by |
|---|---|---|---|---|
| `train.csv` | 4,997,452,288 B (≈4.99 GB) | 125,497,040 | Daily `unit_sales` per `(date, store_nbr, item_nbr)` — the target table — plus `onpromotion` and a row `id` | Preprocessing → Integration → Prepared Data |
| `test.csv` | 126,163,026 B (≈126 MB) | not read | The 15 days to predict (2017-08-16 → 2017-08-31) with `date, store_nbr, item_nbr, onpromotion, id` | **never used** |
| `sample_submission.csv` | 40,445,582 B (≈40 MB) | not read | Submission template (`id, unit_sales`) | **never used** |
| `items.csv` | 101,841 B | 4,100 | Item metadata: `item_nbr, family, class, perishable` | Preprocessing (profile) → Integration (join) |
| `stores.csv` | 1,387 B | 54 | Store metadata: `store_nbr, city, state, type, cluster` | Preprocessing (profile) → Integration (join + holiday mapping) |
| `transactions.csv` | 1,552,637 B | 83,488 | Daily transaction (receipt) count per `(date, store_nbr)` | Preprocessing (profile) → Prepared Data (features) |
| `oil.csv` | 20,580 B | 1,218 | Daily WTI oil price `dcoilwtico` | Preprocessing (imputation) → Integration (join) → Prepared Data (features) |
| `holidays_events.csv` | 22,309 B | 350 | Holidays/events with `type, locale, locale_name, description, transferred` | Preprocessing (profile) → Integration (flags) |

### Raw-data facts that drove the decisions

These are the properties of the original data that every cleaning/integration/feature decision refers to:

1. **`unit_sales` can be negative** — the competition defines negative values as **returns**, not errors.
   Profile: 7,795 negative rows (0.006 %), min −15,372, mean −18.42.
2. **There are no zero-sales rows** — the profile found `zero_sales = 0`. Absence of a `(date, store, item)` row
   therefore means “nothing sold or unknown”, which matters for lag features.
3. **`unit_sales` is fractional** for weighed goods (cheese, deli) — the column is `double`, not integer.
4. **`onpromotion` is missing for 21,657,651 rows (17.26 %)** of the training window, concentrated at the start
   of 2013. `True` = 7,810,622 rows, `False` = 96,028,767.
5. **The training grain is one row per `(date, store, item)`** — 54 stores, ~3,877–4,100 items, 4.5 years of daily data.
6. **`holidays_events.csv` has no store key** — only `locale` (`Local`/`Regional`/`National`) and `locale_name`
   (a city, a state, or `Ecuador`). It must be mapped to stores through `stores.city` / `stores.state`.
7. **`transferred = True` marks a holiday that the government moved** — the original date is not a real holiday;
   the celebration happens on the `type = Transfer` row’s date.
8. **`oil.csv` is a daily series with calendar gaps** — 43 of 1,218 rows have a null price, and dates are missing
   on weekends/holidays.
9. **`transactions.csv` covers only the training window** (2013-01-01 → 2017-08-15) — it cannot be used as a
   same-day feature for the forecast horizon, only lagged.
10. **Date ranges are not aligned** — see the table below.

| Dataset | min date | max date |
|---|---|---|
| train | 2013-01-01 | 2017-08-15 |
| transactions | 2013-01-01 | 2017-08-15 |
| oil | 2013-01-01 | 2017-08-31 |
| holidays_events | 2012-03-02 | 2017-12-26 |

---

## 3. Storage / runtime layout

| Layer | Path | Written by |
|---|---|---|
| Bronze | `abfss://bronze@machinestorge.dfs.core.windows.net/` | manual upload of the extracted zip |
| Silver (cleaned) | `abfss://silver@machinestorge.dfs.core.windows.net/data_cleaned/<name>/` | Preprocessing, cell 37 |
| Silver (integrated) | `abfss://silver@machinestorge.dfs.core.windows.net/data_integrated/sales_integrated/` | Integration, cell 11 |
| Gold | **does not exist** | — |

All writes are `parquet` with `mode("overwrite")`. Bronze is only ever read.
The storage account is `machinestorge`; the notebooks run on Databricks (Spark Connect, Python 3.12) and use
`display()`, whose output is stored in the `.ipynb` as HTML tables — that is the evidence used in this review.

---

## 4. Notebook 1 — `Data Preprocessing.ipynb`

### 4.1 What it does, cell by cell

| Cells | Step |
|---|---|
| 4–10 | Read `train.csv`, print schema, row count, a full profiling aggregation, distinct `id`s, sales percentiles, IQR bounds, negative-sales statistics |
| 12–14 | Read `items.csv`; profile rows, distinct items, nulls, `perishable` range; check `perishable ∈ {0,1}` |
| 16–19 | Read `stores.csv`; profile nulls; check `type ∈ {A..E}`; left-anti joins prove every sales row has a known store and item |
| 21–23 | Read `transactions.csv`; profile nulls/min; check duplicate `(date, store_nbr)` |
| 25–30 | Read `oil.csv`; profile nulls/price range; check duplicate dates; **impute nulls**; verify 0 nulls remain |
| 33–36 | Read `holidays_events.csv`; profile nulls/types/locales; validate `type`/`locale` domains; compare date ranges across datasets |
| 37 | Write all six datasets to `silver/data_cleaned/` as parquet |

### 4.2 Actual profiling results

**train.csv**

| Metric | Value |
|---|---|
| rows | 125,497,040 |
| columns | 6 (`id, date, store_nbr, item_nbr, unit_sales, onpromotion`) |
| date range | 2013-01-01 → 2017-08-15 |
| unit_sales min / max | −15,372 / 89,440 |
| unit_sales mean / std | 8.5549 / 23.6052 |
| negative sales | 7,795 rows (mean −18.42, min −15,372, max −0.002) |
| zero sales | 0 |
| positive sales | 125,489,245 |
| onpromotion True / False | 7,810,622 / 96,028,767 |
| onpromotion null | 21,657,651 (17.26 %) |
| distinct stores / items (approx.) | 54 / 3,877 |
| distinct `id` | 125,497,040 (= row count) |
| nulls in other columns | 0 |

**Percentiles of `unit_sales`** (p25, p50, p75, p95, p99) = **2, 4, 9, 29, 71**
→ IQR bounds computed as `q1=2`, `q3=9`, `IQR=7`, lower **−8.5**, upper **19.5**.

**Dimension tables**

| Table | Rows | Findings |
|---|---|---|
| items | 4,100 | unique `item_nbr`, no nulls, `perishable ∈ {0,1}` |
| stores | 54 | unique `store_nbr`, no nulls, 22 city/state pairs, `type ∈ {A..E}` |
| transactions | 83,488 | no nulls, min `transactions` = 5, **no duplicate `(date, store_nbr)`** |
| oil | 1,218 | **43 null prices**, min 26.19, max 110.62, no non-positive prices, no duplicate dates → 0 nulls after imputation |
| holidays | 350 | no nulls, 6 `type` values, 3 `locale` values |

**Referential integrity:** `train ⋈ items` and `train ⋈ stores` anti-joins both returned **0** rows — every sale
points at a known item and a known store.

### 4.3 Decisions and the evidence behind them

| Decision | Why — evidence from the original data | Cell |
|---|---|---|
| Read every CSV with `header=true, inferSchema=true` | all eight files are headered CSVs; inference produced the expected types (`date`, `double`, `boolean`) | 4, 12, 16, 21, 25, 33 |
| Keep bronze immutable; write only to silver | bronze is the only copy of the 5 GB source | 37 |
| **Impute oil with forward-fill, then backward-fill** | 43/1,218 prices are null (3.5 %) because the oil series has no weekend/holiday quotes; the feature is joined on `date`, so 43 nulls would spread into 125.5 M sales rows. Forward-fill keeps the last known price (no invented trend); backward-fill only covers the leading null `2013-01-01`, which the integration preview confirms becomes 93.14 (the 2013-01-02 price). | 30 |
| **Do not drop negative sales** | 7,795 rows (0.006 %) with mean −18.42 — these are product returns, a real business signal; deleting them would bias the target upward. The decision on how to treat them was left open (see §8). | 10 |
| **Do not filter outliers** | p99 = 71 but max = 89,440; the IQR upper bound 19.5 would cut far more than the tail (mean is 8.55). No clipping rule was applied; the bounds were printed only. | 8–9 |
| No imputation for items/stores/transactions/holidays | every profile reports 0 nulls | 13, 17, 22, 26, 34 |
| Leave `onpromotion` nulls untouched | 21.66 M nulls (17.26 %) sit in the first part of 2013 — a genuine “promotion data was not recorded yet” block, not a random gap; no rule was chosen. | 6 |
| No dedupe on train | `id` is unique (125,497,040 distinct = row count) so there are no exact duplicate rows; a duplicate `(date, store, item)` check was never run. | 6–7 |
| Name the output folder `data_cleaned` | it is a typed parquet copy of bronze plus the oil fix — **no other cleaning is applied** | 37 |

### 4.4 Why this section is **Incomplete**

The notebook **profiles** the data thoroughly but only **changes one thing** (oil). Not done:

* negative `unit_sales` (returns) — no rule (clip to 0 / keep / separate flag);
* `onpromotion` nulls (17.26 %) — no imputation and no `onpromotion_missing` flag;
* outlier treatment — IQR bounds computed, never applied;
* duplicate `(date, store_nbr, item_nbr)` check on `train`;
* no cast/cleanup of `id` (a 125 M-row surrogate key that must not reach the model);
* no validation that the six “cleaned” datasets are row-for-row identical to bronze (except oil).

---

## 5. Notebook 2 — `Data Integation.ipynb`

### 5.1 What it does

1. Reads the six parquet datasets from `silver/data_cleaned/`.
2. `train ⋈ items` on `item_nbr` (broadcast, left) → `⋈ stores` on `store_nbr` (broadcast, left).
3. Adds calendar columns: `year, quarter, month, day, day_of_week, week_of_year, is_weekend`.
4. Inspects `holidays.locale/locale_name` against `stores.city/state` to design the mapping.
5. Builds per-store holiday rows (Local → city, Regional → state, National → all stores), excluding
   `transferred = True`.
6. Aggregates them into nine 0/1 flags per `(date, store_nbr)` and left-joins with `fillna(0)`.
7. Left-joins `oil` on `date`, then `transactions` on `(date, store_nbr)`.
8. Writes `silver/data_integrated/sales_integrated`.

### 5.2 Decisions and the evidence behind them

| Decision | Why — evidence from the original data | Cell |
|---|---|---|
| **Left joins** onto the sales fact table | the anti-joins in Preprocessing proved every sale has a matching item/store (0 orphans), so a left join cannot drop sales; using inner joins would silently lose rows if a dimension were incomplete | 2 |
| **Broadcast** the dimension tables | items = 4,100 rows (101 KB), stores = 54 rows (1.4 KB), oil = 1,218 rows, transactions = 83,488 rows, vs 125,497,040 fact rows — broadcasting avoids shuffling the fact table | 2, 5, 9, 10 |
| Derive calendar features from `date` | the raw fact table has no calendar columns and the grain is one row per store/item/day; retail demand is weekly and seasonal | 3 |
| `is_weekend = day_of_week ∈ {1,7}` | Spark’s `dayofweek` starts at Sunday = 1, so Sunday and Saturday are the weekend | 3 |
| Map holidays through `locale` | `holidays_events.csv` has no `store_nbr`; only `locale` + `locale_name`, so Local must be matched to `stores.city`, Regional to `stores.state`, National to every store (`locale_name = 'Ecuador'`) | 4–5 |
| **Exclude `transferred = True`** | a transferred holiday was moved by the government; the original date is a normal working day, so keeping it would label a normal day as a holiday. The celebration stays on the `type = Transfer` row, which is captured by `is_transfer`. | 5 |
| Inner joins for Local/Regional | only holiday rows whose city/state actually hosts a store are usable; the 19 local cities and 4 regional states are all present in `stores` | 5 |
| Aggregate flags with `max()` | several holiday rows can land on the same `(date, store)`; max collapses them to one 0/1 value. The duplicate check on `(date, store)` returned an empty table. | 6, 8 |
| `fillna(0)` on the nine flags | no holiday row for a store-day means “not a holiday”, not “unknown” | 7 |
| Join oil on `date` | daily macro series; Ecuador is oil-dependent, so the price is a demand driver | 9 |
| Join transactions on `(date, store_nbr)` | the table is store-day grain; the join spreads the store traffic down to every item row | 10 |
| Keep `id` | it is the Kaggle row key; it must be dropped before training | 2 |

### 5.3 Verified output

The preview after every join shows the expected columns and values, e.g. store 25 / item 103665 / 2013-01-01:
`unit_sales = 7.0`, `onpromotion = null`, `family = BREAD/BAKERY`, `city = Salinas`, `state = Santa Elena`,
`is_national_holiday = 1` (New Year), `dcoilwtico = 93.14` (back-filled from 2013-01-02), `transactions = 770`.
That row confirms the holiday mapping, the oil imputation and the transactions join all work end to end.

### 5.4 Gaps in this step

* **No row-count validation after the joins** — fan-out is not measured. Duplicate `(date, store, item)` rows in
  `train` would multiply rows silently.
* `onpromotion` is still `boolean` with 17.26 % nulls.
* `id` is still in the table.
* City/state matching is exact string equality (case-sensitive); any spelling mismatch would drop a holiday.
* Local holidays whose city has no store are dropped by the inner join (expected, but undocumented in the notebook).
* `transactions` is joined for the whole history — it is **not available for the Kaggle test window**, so it must
  only be used in lagged form (which the next notebook does).

---

## 6. Notebook 3 — `Prepared Data(Machine) (1).ipynb`

### 6.1 Feature engineering (cells 4–11)

| Feature group | Definition | Why |
|---|---|---|
| `lag_1, lag_7, lag_14` | the same store/item sale shifted 1, 7 and 14 days (`date_add(date, k)` then join back) | grocery demand has a weekday cycle (7) and a promotion cycle (≈14); `lag_1` captures short-term momentum |
| `rolling_mean_7/14`, `rolling_max_7/14`, `rolling_std_7/14` | window `rangeBetween(−7d, −1d)` / `(−14d, −1d)` **excluding the current day** | level, peak demand and volatility of the recent history, with no same-day leakage |
| `transactions_lag_1/7`, `transactions_rolling_mean_7/14` | the same windows on the store-day transaction count | store traffic is a leading indicator of item sales; lagged because same-day traffic is unknown at forecast time |
| `oil_lag_1/7`, `oil_rolling_mean_7/14` | the same windows on the daily oil price | macro driver of consumer spending; lagged for the same reason |

**Correctness check.** The printed series for store 16 / item 208384 / 2014-07-02 → 2014-07-16 shows
`lag_1` on 07-03 = 5 = `unit_sales` on 07-02, `lag_7` on 07-16 = 7 = `unit_sales` on 07-09,
`lag_14` on 07-16 = 2 = `unit_sales` on 07-02. The shift direction is **correct** (past only).

**Sparse-series behaviour (important).** Because `train.csv` has **no zero-sales rows**, a lag is null whenever
the previous day has no row for that store/item. The preview shows this directly: for store 1 / item 157956 on
2013-01-08, `lag_1`, `lag_7`, `lag_14` and all rolling statistics are null. So “no row” currently becomes “null”,
not “0 sales”.

### 6.2 Feature relevance (cell 14–15) — section 7.1

Features were grouped into eight business groups (Product, Store, Calendar, Holiday, Promotion, Historical Sales,
Historical Transactions, Historical Oil), then each numeric feature was correlated with `unit_sales` on a **1 %
sample** (`seed = 42`, ≈1.25 M rows), with booleans cast to integer.

**Actual correlation results (Pearson, |r| descending):**

| Feature | r |
|---|---|
| rolling_mean_14 | 0.6815 |
| rolling_mean_7 | 0.6527 |
| lag_7 | 0.5259 |
| lag_1 | 0.5187 |
| lag_14 | 0.5106 |
| rolling_max_7 | 0.4989 |
| rolling_max_14 | 0.4610 |
| rolling_std_7 | 0.4270 |
| rolling_std_14 | 0.4224 |
| transactions_lag_7 | 0.1595 |
| transactions_lag_1 | 0.1514 |
| transactions_rolling_mean_14 | 0.1486 |
| transactions_rolling_mean_7 | 0.1462 |
| perishable | 0.0643 |
| onpromotion | 0.0598 |
| is_weekend | 0.0531 |
| oil_rolling_mean_7 | −0.0384 |
| oil_rolling_mean_14 | −0.0364 |
| oil_lag_7 | −0.0353 |
| oil_lag_1 | −0.0348 |
| year | −0.0166 |
| is_additional | 0.0154 |
| day_of_week | −0.0145 |
| day | −0.0135 |
| quarter / month | ≈0.0091 |
| week_of_year | 0.0063 |
| is_holiday / is_work_day / is_event | ≈0.005 |
| is_national_holiday / is_bridge / is_local_holiday / is_transfer | ≤0.0033 |
| is_regional_holiday | −0.0014 |

**Interpretation**

* History dominates: the two rolling means and the three lags carry almost all the linear signal.
* Store traffic (`transactions_*`) is a weak but consistent secondary signal (r ≈ 0.15).
* `perishable` and `onpromotion` are almost flat (r ≈ 0.06). For `onpromotion` this is partly an artefact:
  17.26 % of rows are null (excluded pairwise) and the promotion lift varies strongly by item/family, so a single
  global Pearson coefficient understates it.
* Oil is very weak (r ≈ −0.04), consistent with a macro effect diluted across 4,100 items.
* Holiday flags and calendar components are ≈0 individually — expected, since their effect is concentrated on a
  handful of dates and the linear coefficient averages over the whole year.

**Caveats**

* Pearson only measures **linear** association; tree models can exploit non-linear and interaction effects that
  this table cannot see.
* Only numeric features were tested — `family`, `city`, `state`, `type` and `class` were never assessed.
* A 1 % sample gives approximate coefficients; no confidence intervals were computed.
* This is **relevance**, not **importance**: it is a univariate screen, and it does not account for
  multicollinearity (the lags and rolling means are strongly correlated with each other).
* The result table is stored as an HTML cell output, so it is reproducible only by re-running the notebook.

### 6.3 What is missing from this notebook

The notebook stops at cell 16 (an empty cell) right after the correlation table. There is no feature importance,
no selection, no leakage audit, no frozen feature list/target, no encoding, no gold write and no model.

---

## 7. Progress review against the checklist

Legend: ✅ **Verified** = implemented in the notebooks and confirmed against their outputs ·
⚠️ **Incomplete** = partially implemented, with the missing part named ·
⬜ **Not done** = no implementation found.

### Section 1 — Azure Infrastructure Setup — ✅ Verified

Evidence: ADLS Gen2 storage account `machinestorge` with `bronze` and `silver` containers, accessed over `abfss://`
from Databricks; parquet writes on both layers.
Scope note: there is **no `gold` container/path anywhere** in the notebooks (that belongs to Section 9), and no
Key Vault / ML workspace evidence in these files.

### Section 2 — Data Collection — ✅ Verified

Evidence: the bronze listing returns the 8 Favorita files (train, test, sample_submission, items, stores,
transactions, oil, holidays_events).

### Section 3 — Data Profiling — ✅ Verified

Evidence: row counts, schema, nulls per column, distinct keys, percentiles, negative/zero/positive splits,
referential-integrity anti-joins, duplicate checks on transactions/oil/holiday, and cross-dataset date ranges —
all with stored results (see §4.2).

### Section 4 — Data Preprocessing — ⚠️ Incomplete

Verified parts: type inference, null profiling, referential integrity, duplicate checks on the side tables,
oil imputation with post-check (0 nulls), and the silver write.
Missing exactly:
* no rule for the 7,795 negative `unit_sales` (returns);
* no handling of the 21,657,651 null `onpromotion` values (17.26 %) and no missing-flag;
* IQR bounds computed (−8.5 / 19.5) but **never applied** — outliers untouched;
* no duplicate `(date, store_nbr, item_nbr)` check on `train`;
* no removal of the `id` surrogate key;
* `data_cleaned/` contains an unchanged copy of train/items/stores/transactions/holidays (only oil differs), so the
  folder name overstates the work.

### Section 5 — Data Integration — ✅ Verified

Evidence: items → stores → holiday flags → oil → transactions joins are implemented, the holiday mapping is
locale-aware, transferred holidays are excluded, and the previews confirm correct values.
Minor gaps: no post-join row-count assertion and no explicit fan-out check.

### Section 6 — Feature Engineering — ✅ Verified

Evidence: `lag_1/7/14`, rolling mean/max/std over 7 and 14 days with a strictly backward window,
transaction features (lag + rolling) and oil features (lag + rolling); lag correctness verified on a real
store/item series (see §6.1).
Gaps (carried into Section 7): sparse-series lags/rolling are null rather than 0, and no feature-store/gold write.

### Section 7 — Feature Selection

| Item | Status | Detail |
|---|---|---|
| Analyze Feature Relevance | ✅ Verified | 8 feature groups + Pearson correlation against `unit_sales` on a 1 % sample; results stored (rolling_mean_14 = 0.68 … is_regional_holiday = −0.001). Caveats: numeric features only, 1 % sample, linear only. |
| Analyze Feature Importance | ⬜ Not Done | No mutual information, permutation importance, SHAP or model-based importance. |
| Select Relevant Features | ⬜ Not Done | No threshold, no drop list, no final column set. |
| Prevent Data Leakage | ⬜ Not Done | The lag/rolling windows are leakage-safe by construction (backward-only), but there is no formal audit, no split and no check that every feature is known at prediction time. |
| Define Final ML Features & Target (`unit_sales`) | ⬜ Not Done | Only a `target_column = "unit_sales"` variable exists; the feature list is not frozen and transformations (log1p, clipping) are not defined. |

### Section 8 — Categorical Encoding — ⬜ Not Done

Current state: `family`, `city`, `state`, `type`, `class`, `cluster` are still strings/ints as loaded;
`onpromotion` is boolean; the nine holiday flags are integers.
* Handle Categorical Features — ⬜
* Handle Boolean Features & Missing Values — ⬜ (`onpromotion` stays boolean with nulls)
* Analyze Outliers — ⬜ (bounds computed in preprocessing, never acted on)
* Choose Encoding Method (One-Hot / Label / Target) — ⬜
* Apply Categorical Encoding — ⬜
* Verify Encoded Features — ⬜

### Section 9 — Gold Layer — ⬜ Not Done

* Prepare ML-Ready Dataset — ⬜ (feature table exists only in memory / parquet under `silver/data_integrated`);
* Validate Final Dataset — ⬜ (no null/dtype/cardinality/leakage report);
* Save Final Dataset in Gold — ⬜ (no gold container or path exists).

### Section 10 — Machine Learning — ⬜ Not Done

* Chronological Train/Validation/Test Split — ⬜
* Baseline Model — ⬜
* Train Forecasting Models — ⬜
* Hyperparameter Tuning — ⬜
* Evaluation & Comparison — ⬜
* Error Analysis — ⬜
* Select & Save Best Model — ⬜

### Section 11 — RAG & Model Integration — ⬜ Not Done

### Section 12 — Final Delivery — ⬜ Not Done

---

## 8. Known issues / technical debt

1. **Sparse-series nulls.** `train.csv` has no zero-sales rows, so `lag_*` and `rolling_*` are null whenever the
   previous days had no row. The preview shows a row with every history feature null. Modelling needs an explicit
   policy (reindex to a dense grid, fill with 0, or forward-fill per store/item).
2. **`onpromotion` nulls (17.26 %).** Left as null; a model will either drop 17 % of rows or need imputation plus a
   `onpromotion_missing` flag.
3. **Returns.** 7,795 negative sales flow into every lag and rolling mean; the target itself must be handled before
   using a log metric.
4. **No split yet, but features were computed on the full history.** The windows are backward-only, so no future
   value leaks; however, a chronological split and a leakage audit are still required before training.
5. **No post-join validation.** A duplicate `(date, store, item)` in `train` would silently multiply rows in the
   lag joins.
6. **`transactions` is train-only.** It is a valid lagged feature for training/validation but unavailable for the
   Kaggle test window.
7. **`id` is still in the table** (125 M-row surrogate key) and must be dropped.
8. **`data_cleaned/` naming** — the folder holds an unchanged copy of most datasets; only oil was changed.
9. **`class` is stored as an integer** but is a categorical code (337 levels) — it must not be treated as a
   continuous feature.
10. **Correlation table is a univariate, sample-based screen** — not a substitute for feature importance.

---

## 9. Next Steps (prioritised)

### P0 — finish preprocessing and freeze the dataset (blocks everything else)

1. **Decide and implement the returns rule.** Recommended: clip `unit_sales` at 0 for training and add an
   `is_return` flag, documenting the 7,795 affected rows.
2. **Handle `onpromotion` nulls.** Impute by item/store promotion history or default to False **plus** an
   `onpromotion_unknown` flag; verify the null share drops from 17.26 % to 0.
3. **Treat outliers.** Apply the already-computed IQR bound or a p99.9 cap; store the row counts removed.
4. **Check duplicates** on `(date, store_nbr, item_nbr)` in `train` and drop them if any exist.
5. **Fix the sparse-series problem**: build a dense `(store × item × date)` grid or explicitly fill missing history
   with 0 and add an `has_history` flag; re-verify the lag example (store 16 / item 208384).
6. **Chronological split**: train 2013-01-01 → 2017-03-31, validation 2017-04-01 → 2017-06-30, holdout
   2017-07-01 → 2017-08-15; use `test.csv` (2017-08-16 → 2017-08-31) as the final submission set. No shuffling.
7. **Leakage audit**: assert every feature timestamp < target date; drop same-day `transactions` from the test
   path.

### P1 — feature selection, encoding and the gold layer

8. **Analyze feature importance** with a tree model / permutation importance / SHAP on the validation window and
   replace the univariate screen with a model-based ranking.
9. **Select the final feature set** (also test the categorical features that the correlation step skipped).
10. **Define the final target**: `log1p(unit_sales)` for training, **NWRMSLE** for evaluation, with the competition
    weight 1.25 for `perishable = 1` and 1.0 otherwise.
11. **Encode categoricals**: one-hot for `type` (5), `city` (22), `state` (16), `cluster` (17); label/target
    encoding for `family` (33) and `class` (337) depending on the chosen model; cast booleans to `int8`.
12. **Verify encoded features**: no nulls, correct dtypes, expected cardinality, and no constant columns.
13. **Write the gold dataset** (`gold/ml_ready/`, partitioned by year/month) with a validation report (row counts,
    null %, target distribution, split boundaries) and a frozen schema version.

### P2 — modelling

14. **Baselines**: last-value (`lag_1`) and seasonal naive (`lag_7`) scored with NWRMSLE on the validation window.
15. **Train LightGBM/XGBoost** on `log1p(unit_sales)` with perishable sample weights and early stopping.
16. **Hyperparameter tuning** (Optuna) against the validation window.
17. **Evaluation & comparison** table (NWRMSLE / RMSE / MAE per model and per family), then **error analysis**
    by family, store, promotion status and holiday.
18. **Save the best model** and its feature importance; retrain on train + validation for the final 15-day forecast
    on `test.csv` and produce a submission.

### P3 — RAG and delivery

19. Build the RAG knowledge base (product families, stores, holidays/events, forecast outputs) and the retrieval
    layer.
20. Integrate the forecasting model into the RAG assistant (tool/function call returning forecasts on demand).
21. Final delivery: architecture document, model card, dashboard, and the presentation.

---

## 10. How to reproduce

1. Upload `favorita-grocery-sales-forecasting1.zip` from the Drive “Data” folder, extract it, and copy the eight
   CSVs into `abfss://bronze@machinestorge.dfs.core.windows.net/`.
2. Run `Data Preprocessing.ipynb` → writes `silver/data_cleaned/` (train, items, stores, transactions, oil, holidays).
3. Run `Data Integation.ipynb` → writes `silver/data_integrated/sales_integrated/`.
4. Run `Prepared Data(Machine) (1).ipynb` → builds the lag/rolling/transaction/oil features and prints the
   correlation table.
5. The result tables (row counts, percentiles, correlation coefficients) are embedded as HTML outputs in the
   `.ipynb` files, so the numbers in this document can be re-checked without re-running the cluster.

# StockSense deck — sources

Every figure, percentage, row count and named claim in `StockSense-Deck.pptx` traces to a row below.
Paths are relative to the repository root and exist at that exact spelling.

## 1. Artifact table

| # | Path | Kind | What it proves |
|---|---|---|---|
| A1 | `README.md` | documentation | The pipeline map, the exact notebook names, all row counts, null shares, percentiles, correlation table, layer paths, and the explicit "not done" list for Sections 7–12. |
| A2 | `Data Preprocessing.ipynb` | notebook (Databricks export) | Notebook 1: profiling of the 8 bronze files, oil imputation, write of 6 datasets to silver. |
| A3 | `Data Integation.ipynb` | notebook (Databricks export) | Notebook 2: joins, calendar columns, 9 holiday flags, oil/transactions joins, write of `sales_integrated`. (Spelling on disk: "Integation".) |
| A4 | `Prepared Data(Machine) (1).ipynb` | notebook (Databricks export) | Notebook 3: lag/rolling/transaction/oil features and the Pearson relevance screen. |
| A5 | `notebooks/01_data_understanding.ipynb` … `notebooks/06_promotion_impact.ipynb` | notebook stubs | Each contains one markdown cell and zero code cells — the local ML track was never written. |
| A6 | `notebooks/07_rag_prototype.ipynb` | notebook | RAG prototype: PDF chunking, BM25 retrieval, retrieval-quality tests and guardrail checks (cells only; no outputs are stored). |
| A7 | `dashboard/plotly_app/app.py` | dashboard entry | Dash app, port 8050, 4 pages, callbacks, sample subtitle "10 stores · 237 items · Jan 2013 – Aug 2017". |
| A8 | `dashboard/plotly_app/data.py` | dashboard module | Loads `dashboard/data/*.csv`; defines `metrics()`, `promotion_by_type()`, `heat_matrix()`; `Promo Lift % (observed)` formula (lines 344–346). |
| A9 | `dashboard/plotly_app/figures.py` | dashboard module | The Plotly chart builders used on the dashboard slides (`monthly_line`, `lift_bar`, `heatmap`). |
| A10 | `dashboard/plotly_app/pages.py` | dashboard module | The four page layouts and the panels that host the figures. |
| A11 | `dashboard/plotly_app/theme.py` | style module | Palette tokens and the `Segoe UI` font family (lines 3–15). |
| A12 | `dashboard/plotly_app/assets/style.css` | style | CSS custom properties mirroring the palette; `--panel-2: #12182B` on line 6. |
| A13 | `dashboard/theme.json` | style | The Power BI theme named "StockSense Dark". |
| A14 | `dashboard/data/sales.csv` | data sample | 10 stores × 237 items, 2013-01-01 → 2017-08-15, 1,568,709 fact rows (the committed dashboard sample). |
| A15 | `dashboard/data/{items,stores,transactions,oil,holidays}.csv` | data sample | The dimension tables the dashboard joins to the sample. |
| A16 | `dashboard/StockSense_Dashboard_Plotly.pdf` | saved render | The four dashboard pages rendered from the live Dash app (page images used on slide 12). |
| A17 | `dashboard/StockSense_Report.html` | saved export | Self-contained HTML report of the dashboard data. |
| A18 | `app/api/main.py` | backend | FastAPI app `StockSense` 0.4.0; `/api/ask` chat endpoint; `/api/forecast`, `/api/promo-impact`, `/api/procurement`. |
| A19 | `app/web/index.html` | frontend | The three-tool web UI plus the help-chat panel. |
| A20 | `app/web/static/app.js` | frontend | Chat behaviour and suggested questions. |
| A21 | `src/stocksense/rag/assistant.py` | RAG module | `ProcureAssistant`: guardrails → BM25 retrieval over the knowledge-base PDF → optional SQL → answer; defaults point at `docs/knowledge_base/StockSense_Knowledge_Base.pdf`. |
| A22 | `src/stocksense/rag/retriever.py` | RAG module | Dependency-free BM25 retriever with a synonym/plural tokenizer. |
| A23 | `src/stocksense/rag/guardrails.py` | RAG module | Question gating and read-only SQL validation. |
| A24 | `src/stocksense/rag/text_to_sql.py` | RAG module | Optional text-to-SQL against DuckDB; `available` is false when the warehouse file is absent. |
| A25 | `configs/rag.yaml` | config | Knowledge-base path `docs/knowledge_base/StockSense_Knowledge_Base.pdf`, optional warehouse `data/warehouse/stocksense.duckdb`. |
| A26 | `docs/knowledge_base/StockSense_Knowledge_Base.pdf` | asset | The generated FAQ/guide PDF the retriever indexes ("Days to forecast: 1 to 16"). |
| A27 | `scripts/build_knowledge_base.py` | script | Generates A26; the 1–16 day horizon statement is on line 70. |
| A28 | `requirements.txt` | requirements | Runtime deps: fastapi, uvicorn, pydantic, pypdf, reportlab, pyyaml, duckdb, google-genai, pytest, httpx. |
| A29 | `pyproject.toml` | requirements | Package name `stocksense`, pytest `pythonpath = ["src", "."]`. |
| A30 | `Makefile` | build | `make kb`, `make app` (uvicorn, port 8000), `make test`. |
| A31 | `models/forecasting/.gitkeep`, `models/promo_impact/.gitkeep` | placeholder | No trained model artifact is committed (directories hold only .gitkeep). |
| A32 | `outputs/forecasts/.gitkeep`, `outputs/promo_impact/.gitkeep`, `outputs/reports/.gitkeep` | placeholder | No forecast, metric or report output is committed. |
| A33 | `tests/test_api_contract.py` | test | API contract incl. the chat answer "16" for the forecast-horizon question. |
| A34 | `tests/test_rag_guardrails.py`, `tests/test_llm.py` | test | Guardrail and LLM-wrapper behaviour; the suite passes (18 tests). |
| A35 | `dashboard/StockSense_Presentation.pptx` | saved deck | Earlier dashboard-only 19-slide deck (not this deliverable); evidence the dashboard figures can be built. |
| A36 | `.env.example` | config | Environment variables expected by the backend (LLM/model endpoints). |

## 2. Pipeline map (from the notebooks)

| Stage | Notebook (exact file name) | Reads | Writes | Layer / path |
|---|---|---|---|---|
| 1 | `Data Preprocessing.ipynb` | 8 CSVs in bronze | 6 parquet datasets: train, items, stores, transactions, oil, holidays | `abfss://silver@machinestorge.dfs.core.windows.net/data_cleaned/<name>/` |
| 2 | `Data Integation.ipynb` | `data_cleaned/*` | `sales_integrated` | `abfss://silver@machinestorge.dfs.core.windows.net/data_integrated/sales_integrated/` |
| 3 | `Prepared Data(Machine) (1).ipynb` | `sales_integrated` | feature table in memory only | no write — no gold layer exists |

Bronze: `abfss://bronze@machinestorge.dfs.core.windows.net/` (8 Favorita files). Gold: absent.

## 3. Dashboard inventory

- Entry point: `dashboard/plotly_app/app.py` — `app.run(host="127.0.0.1", port=8050)`.
- Command: `python dashboard/plotly_app/app.py`.
- Framework: Dash / Plotly (installed: Dash 4.5.2, Plotly 7.2.0).
- Data: hard-coded relative paths under `dashboard/data/` (`data.py:19`, lines 63–124).
- Pages: Executive, Seasonality, Promotion, Holidays (`pages.py:97,144,190,232`).
- Saved outputs: `dashboard/StockSense_Dashboard_Plotly.pdf`, `dashboard/StockSense_Report.html`, `dashboard/StockSense_Dashboard_Report.pdf`.

## 4. Model inventory (Phase 0 result)

| Item | Status | Evidence |
|---|---|---|
| Trained model artifact (`.pkl`, `.joblib`, `.lgb`, MLflow) | **absent** | A31/A32 contain only `.gitkeep`; no metric file anywhere |
| Training code | **absent** (placeholders only) | `src/stocksense/models/forecasting/*.py` are one-line placeholder docstrings |
| Local ML notebooks 01–06 | **stubs** | A5: one markdown cell, zero code cells |
| Databricks ML section (README §7, Section 10) | **not done** | A1 marks split, baseline, training, tuning, evaluation as ⬜ |
| Pearson relevance screen | **done** | A1 §6.2 / A4 — values quoted on slide 8 |
| Observed promotion lift (EDA, not a model) | **done** | A8 `metrics()` → `Promo Lift % (observed)` = 0.5464 on the sample |
| RAG retrieval + guardrails | **built** (software) | A21–A24; tests A33–A34 pass |
| LLM answer mode | **configured, not verified** | requires `GEMINI_API_KEY`/`.env`; extractive mode is the default without a key |
| Text-to-SQL | **configured, inactive** | `text_to_sql.py` needs `data/warehouse/stocksense.duckdb`, which is absent |

## 5. Palette origins

| Token | Hex | Origin |
|---|---|---|
| background | `#07101F` | `dashboard/plotly_app/theme.py:3` |
| surface | `#0F1730` | `dashboard/plotly_app/theme.py:4` |
| surface-raised | `#12182B` | `dashboard/plotly_app/assets/style.css:6` |
| border | `#1C2740` | `dashboard/plotly_app/theme.py:5` |
| text | `#E8ECFF` | `dashboard/plotly_app/theme.py:6` |
| text-muted | `#93A1CC` | `dashboard/plotly_app/theme.py:7` |
| accent | `#35E0A1` | `dashboard/plotly_app/theme.py:8` |
| accent-soft | `#0FB5A0` | `dashboard/plotly_app/theme.py:12` |
| positive | `#35E0A1` | `dashboard/plotly_app/theme.py:8` |
| warning | `#FFC53D` | `dashboard/plotly_app/theme.py:9` |
| negative | `#FF5D8F` | `dashboard/plotly_app/theme.py:10` |
| series list | `#35E0A1 #FFC53D #FF5D8F #5B3DF0 #0FB5A0 #8FB3FF` | `dashboard/plotly_app/theme.py:8-13` |
| font family | `Segoe UI` | `dashboard/plotly_app/theme.py:15`, `dashboard/plotly_app/assets/style.css:22` |

## 6. Gaps labelled in the deck

| Gap | Slide | Missing file / step |
|---|---|---|
| 16-day horizon, forecast origins, train/test split | 7, 11, 14 | No split code exists; README §9 P0.6 proposes the chronological split; `test.csv` (2017-08-16 → 2017-08-31) is never read (README §2) |
| Trained models and metrics | 9, 11, 14 | `models/*/.gitkeep`; `outputs/forecasts/.gitkeep` |
| Gold layer | 4 | No gold container/path in any notebook (README §3, §7 Section 9) |
| Actual vs predicted chart | 14 | No forecast CSV exists; needs trained model + `outputs/forecasts/<model>.csv` |
| Text-to-SQL warehouse | 15 | `data/warehouse/stocksense.duckdb` absent (`configs/rag.yaml:2`) |
| Retrieval-quality numbers | 15 | `notebooks/07_rag_prototype.ipynb` stores no outputs |
| Categorical encoding / feature selection | 8, 10 | README §7 Sections 7–8 marked not done |

## 7. Trace — slide claims

| Slide | Claim on slide | Source row |
|---|---|---|
| 1 | 125,497,040 training rows; 54 stores | A1 §2, §4.2 |
| 3 | Table row counts (4,100 / 54 / 83,488 / 1,218 / 350); 8 bronze files; target `unit_sales` | A1 §2, §4.2 |
| 4 | Container and layer paths; no gold | A1 §3 |
| 5 | 7,795 negative rows (0.006 %); 21,657,651 null promotions (17.26 %); 43 oil nulls → 0; percentiles 2/4/9/29/71; 0 orphan joins | A1 §4 |
| 6 | 9 holiday flags; transferred excluded; join keys; broadcast | A1 §5 |
| 7 | lag 1/7/14; 7/14-day windows; no split/horizon code | A1 §6.1, §7; A4 |
| 8 | r = 0.6815 / 0.6527 / 0.5259 / 0.5187 / 0.1595 / 0.0598 / −0.0348 / 0.0643 / 0.0531; 1 % sample, seed 42 | A1 §6.2 |
| 9 | No model artifact; 18 passing tests | A31, A32, A33, A34 — `pytest -q` run |
| 10 | Planned baselines / LightGBM / Optuna / error analysis | A1 §9 P2 |
| 11 | NWRMSLE with 1.25 perishable weight; split dates | A1 §9 P1.10, P0.6 |
| 12 | Entry command, port 8050, 4 pages, Dash/Plotly versions | A7, A10, `pip list` |
| 13 | Monthly units; lift by family; month × weekday heatmap; lift +54.6 %; 42.9 M units; 31.6 M transactions | A8, A9, A14 (computed live across all sample rows) |
| 14 | No forecast output | A32 |
| 15 | Chat UI, BM25, guardrails, optional Gemini/SQL; "1 to 16" horizon | A18–A27 |
| 16 | Poster counts repeat slides 1–15 | as above |
| 17 | Every stack item | A1, A28, A29, `pip list` (Dash 4.5.2, Plotly 7.2.0, pandas 3.1.2, NumPy 2.5.5) |
| 18 | Learned/next/team | A1 §8, §9 |

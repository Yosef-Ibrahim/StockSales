<![CDATA[<div align="center">

# 🧠 ProcureIQ — Intelligent Procurement Intelligence System

> **Transforming Oracle ERP procurement workflows with AI-driven supplier scoring, RAG-powered decision support, demand forecasting, and autonomous agentic orchestration.**

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Azure ML](https://img.shields.io/badge/Azure_ML-Cloud_Native-0089D6?style=for-the-badge&logo=microsoft-azure&logoColor=white)](https://azure.microsoft.com/en-us/products/machine-learning)
[![Oracle](https://img.shields.io/badge/Oracle-ERP_Integration-F80000?style=for-the-badge&logo=oracle&logoColor=white)](https://oracle.com)
[![RAG](https://img.shields.io/badge/RAG-LangChain_+_VectorDB-6E40C9?style=for-the-badge)](https://langchain.com)
[![MLflow](https://img.shields.io/badge/MLflow-Model_Registry-0194E2?style=for-the-badge&logo=mlflow&logoColor=white)](https://mlflow.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](LICENSE)

</div>

---

## 🌟 Project Vision

**ProcureIQ** is not just another ML project applied to a generic dataset.
It is a **production-grade intelligent procurement system** built on top of a **real Oracle ERP procurement cycle**, solving a genuine business problem that costs organizations millions annually: **"How do we select the best supplier — intelligently?"**

The procurement lifecycle — from **Purchase Request → Purchase Order → Supplier Selection → Delivery → Payment Memo** — is traditionally manual, slow, and biased toward price alone. ProcureIQ disrupts this with a unified AI platform that:

- 🤖 **Scores & ranks suppliers** using historical ML models (pricing, quality, on-time delivery, return rates)
- 📦 **Forecasts demand** so procurement teams know *what to order, how much, and when*
- 💬 **Answers procurement queries** via a RAG-powered conversational assistant trained on company policy & historical contracts
- 📊 **Explains every decision** through interactive dashboards with XAI (SHAP-based explanations)
- 🕵️ **Autonomously orchestrates** the end-to-end procurement evaluation using an Agentic AI pipeline

---

## 🏆 Why This Domain? — The Business Case

| Pain Point | Current Reality | ProcureIQ Solution |
|---|---|---|
| Supplier Selection | Manual, price-only judgment | ML Scoring Model with 7+ behavioral KPIs |
| Purchase Forecasting | Ad-hoc / Spreadsheets | Time-series + ML demand forecasting |
| Contract & Policy Queries | Hours searching documents | RAG Chatbot — instant answers |
| Decision Transparency | "Trust the buyer" | SHAP-powered Explainability Dashboard |
| End-to-End Workflow | Human-in-loop bottlenecks | Agentic AI orchestration pipeline |

---

## 🎯 Recommended Domain Name

```
procureiq.ai   /   supplieriq.ai   /   nexaprocure.io
```

> **Top Pick: `ProcureIQ`** — combines "Procurement" + "Intelligence Quotient". Memorable, enterprise-ready, globally unique.

---

## 🧩 System Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                        Oracle ERP Data Layer                         │
│   (Purchase Requests · Purchase Orders · Invoices · Receipts)        │
└──────────────────────────────┬──────────────────────────────────────┘
                               │
                    ┌──────────▼──────────┐
                    │   Data Engineering   │
                    │  ETL · Feature Store │
                    │  Azure Data Lake     │
                    └──────────┬──────────┘
          ┌────────────────────┼────────────────────┐
          │                    │                    │
 ┌────────▼────────┐  ┌────────▼────────┐  ┌───────▼────────┐
 │  ML Supplier    │  │ Demand Forecast  │  │  RAG Chatbot   │
 │  Scoring Engine │  │ (Time-Series +   │  │ (LangChain +   │
 │  XGBoost / RF   │  │  Prophet / LSTM) │  │  Vector Search)│
 └────────┬────────┘  └────────┬────────┘  └───────┬────────┘
          │                    │                    │
          └────────────────────▼────────────────────┘
                               │
                    ┌──────────▼──────────┐
                    │   Agentic AI Layer  │
                    │  AutoGen / LangGraph│
                    │  Orchestration      │
                    └──────────┬──────────┘
                               │
                    ┌──────────▼──────────┐
                    │  Dashboard & API    │
                    │  Streamlit + FastAPI│
                    │  Power BI / Grafana │
                    └─────────────────────┘
```

---

## 🛠️ Technology Stack

| Layer | Tools |
|---|---|
| **Data Engineering** | Python, Pandas, Azure Data Factory, Azure Data Lake |
| **Feature Store** | Feast / Azure ML Feature Store |
| **ML Models** | XGBoost, Random Forest, Prophet, LSTM Autoencoder |
| **RAG Pipeline** | LangChain, Azure Cognitive Search, OpenAI Embeddings |
| **Agentic AI** | AutoGen / LangGraph, Tool-use Agents |
| **Model Tracking** | MLflow, Azure ML Registry |
| **Explainability** | SHAP, LIME |
| **API Layer** | FastAPI, Docker |
| **Dashboard** | Streamlit, Power BI |
| **Cloud** | Azure Machine Learning, Azure Functions |

---

## 👥 Team Roadmap — 5 Members, 5 Milestones

> Tasks are distributed **equally and fairly** across 5 milestones. Each member owns a primary domain but **all contribute** to integration and final delivery.

---

### 🏷️ Member Roles

| # | Role Title | Primary Focus |
|---|---|---|
| **M1** | Data Engineer | Data pipelines, ETL, Feature Store |
| **M2** | ML Engineer | Supplier Scoring Model, Demand Forecasting |
| **M3** | RAG Engineer | Chatbot, Vector Search, LLM Integration |
| **M4** | MLOps & Cloud | Deployment, Monitoring, Azure Infrastructure |
| **M5** | AI Product & XAI | Dashboard, Explainability, Agentic AI |

---

## 📍 Milestone 1 — Data Collection, Engineering & Exploration

> **Goal:** Build the data foundation — ingest Oracle ERP data, clean it, engineer features, and produce an EDA report.

---

### 👤 M1 — Data Engineer

- [ ] Design the Oracle ERP data extraction schema (Purchase Requests, POs, Receipts, Invoices)
- [ ] Write Python ETL scripts to extract, transform, and load procurement data into Azure Data Lake
- [ ] Implement data validation rules (null checks, type enforcement, duplicate detection)
- [ ] Build a Bronze → Silver → Gold data pipeline (raw → cleaned → enriched)
- [ ] Create a data dictionary documenting every field and its business meaning

### 👤 M2 — ML Engineer

- [ ] Profile raw supplier data: identify key KPI fields (price, quality score, delivery rate, return rate)
- [ ] Engineer supplier-level features: rolling 30/90/180-day averages per supplier per item category
- [ ] Handle missing and imbalanced supplier data (imputation strategies, outlier detection)
- [ ] Create the **Supplier Performance Score** ground truth label from historical data
- [ ] Generate a comprehensive EDA report with correlation heatmaps and distribution plots

### 👤 M3 — RAG Engineer

- [ ] Collect procurement knowledge base: policies, standard contracts, supplier FAQs, ERP documentation
- [ ] Preprocess text corpus: tokenization, chunking, metadata tagging
- [ ] Perform EDA on text data: query frequency distribution, document lengths, topic modeling
- [ ] Set up Azure Blob Storage for raw document storage with version control
- [ ] Define retrieval evaluation dataset (25+ question-answer pairs from domain experts)

### 👤 M4 — MLOps & Cloud

- [ ] Set up Azure Resource Group, Data Lake Gen2, and Key Vault secrets
- [ ] Configure Azure Data Factory pipelines for automated Oracle data ingestion
- [ ] Implement data versioning and lineage tracking using Azure ML datasets
- [ ] Set up Git repository structure with branching strategy (main / develop / feature/*)
- [ ] Create CI pipeline skeleton (GitHub Actions / Azure DevOps) for linting and testing

### 👤 M5 — AI Product & XAI

- [ ] Define business KPIs: what does a "good supplier recommendation" look like? Define success metrics
- [ ] Map the full procurement process flow and identify all AI touchpoints
- [ ] Design wireframes for the final dashboard (Streamlit / Power BI layout mockups)
- [ ] Set up project management board (Notion / GitHub Projects) and track all tasks
- [ ] Write the project proposal document: problem statement, scope, expected outcomes

---

## 📍 Milestone 2 — Model Development & Evaluation

> **Goal:** Build, train, and evaluate all core ML models — Supplier Scoring, Demand Forecasting, and RAG Pipeline.

---

### 👤 M1 — Data Engineer

- [ ] Build the **Feature Store** — centralized repository for all engineered features (online + offline)
- [ ] Implement feature pipelines that recompute supplier KPI features on new data weekly
- [ ] Create train/validation/test splits with temporal awareness (no data leakage across time)
- [ ] Build the demand forecasting dataset: aggregate historical PO quantities by item/category/month
- [ ] Document all feature definitions, computation logic, and update schedules

### 👤 M2 — ML Engineer

- [ ] Train **Supplier Scoring Model**: XGBoost, Random Forest, LightGBM — compare results
- [ ] Train **Demand Forecasting Model**: Prophet (baseline), then LSTM for capturing seasonality
- [ ] Evaluate supplier model: Precision@K, NDCG, ranking correlation vs. actual outcomes
- [ ] Evaluate forecast model: MAPE, RMSE, MAE across item categories
- [ ] Perform hyperparameter tuning using Optuna / Bayesian optimization

### 👤 M3 — RAG Engineer

- [ ] Create vector embeddings for the procurement knowledge base (OpenAI / Sentence-Transformers)
- [ ] Set up vector database: Azure Cognitive Search or ChromaDB / FAISS
- [ ] Build the RAG pipeline: retriever + re-ranker + LLM generation (LangChain)
- [ ] Evaluate RAG: BLEU, ROUGE, faithfulness score, answer relevance
- [ ] Fine-tune retrieval: test hybrid search (keyword + semantic) vs. dense-only

### 👤 M4 — MLOps & Cloud

- [ ] Set up **MLflow** tracking server for all experiments (parameters, metrics, artifacts)
- [ ] Log all model training runs with reproducible configs (YAML-based configs)
- [ ] Register best model versions in Azure ML Model Registry
- [ ] Implement cross-validation with proper time-series fold strategy
- [ ] Write automated testing for feature pipelines (pytest + Great Expectations)

### 👤 M5 — AI Product & XAI

- [ ] Integrate **SHAP** explanations into the Supplier Scoring Model output
- [ ] Generate SHAP summary plots, force plots, and waterfall charts per recommendation
- [ ] Design the "Why this supplier?" explanation card for the dashboard
- [ ] Compare supplier ranking vs. historical human decisions — identify bias patterns
- [ ] Create a model card documenting fairness, limitations, and intended use

---

## 📍 Milestone 3 — Advanced Techniques & Cloud Deployment

> **Goal:** Deploy all models as production-ready Azure APIs and build the Agentic AI orchestration layer.

---

### 👤 M1 — Data Engineer

- [ ] Productionize feature pipelines with scheduling via Azure Data Factory triggers
- [ ] Build real-time feature serving endpoint for online inference (supplier lookup in <100ms)
- [ ] Implement incremental data loading — only process new transactions since last run
- [ ] Set up data quality monitoring alerts (row count drops, null spikes, schema changes)
- [ ] Create data lineage documentation from Oracle source to final model features

### 👤 M2 — ML Engineer

- [ ] Containerize Supplier Scoring model with Docker (FastAPI inference server)
- [ ] Deploy model to **Azure Container Instances** (ACI) as a REST endpoint
- [ ] Build the forecast API: given item category + horizon, return predicted quantities + confidence intervals
- [ ] Implement ensemble approach: combine XGBoost scores with forecast signals for richer ranking
- [ ] Stress-test inference API: latency, throughput, memory profiling

### 👤 M3 — RAG Engineer

- [ ] Deploy RAG chatbot backend as Azure App Service (FastAPI)
- [ ] Integrate chatbot with procurement domain: answer "Which supplier delivered on time for Category X last quarter?"
- [ ] Add **tool-use capability** to the RAG agent: it can query the ML scoring API to include live scores in answers
- [ ] Secure chatbot endpoint with Azure AD authentication
- [ ] Implement conversation memory: multi-turn procurement Q&A sessions

### 👤 M4 — MLOps & Cloud

- [ ] Set up **Azure ML Managed Endpoints** for scalable model serving
- [ ] Implement blue/green deployment strategy for zero-downtime model updates
- [ ] Configure auto-scaling rules for the inference endpoints (CPU/request-based scaling)
- [ ] Set up Azure Monitor alerts for endpoint latency, error rates, and throughput
- [ ] Create Infrastructure-as-Code (ARM templates / Bicep) for all Azure resources

### 👤 M5 — AI Product & XAI

- [ ] Build the **Agentic AI Orchestrator** using AutoGen / LangGraph
  - [ ] Agent 1 — Procurement Analyst: reads new purchase requests from the system
  - [ ] Agent 2 — Supplier Scout: calls the ML scoring API and returns top-K ranked suppliers
  - [ ] Agent 3 — Forecast Checker: validates if stock levels require urgent ordering
  - [ ] Agent 4 — Report Writer: synthesizes findings into a procurement recommendation memo
- [ ] Implement agent-to-agent communication protocol and error handling
- [ ] Add human-in-the-loop checkpoint: agent pauses for approval before finalizing recommendation

---

## 📍 Milestone 4 — MLOps, Monitoring & Interactive Dashboard

> **Goal:** Enable continuous monitoring, automated retraining, and deliver the full explainability dashboard.

---

### 👤 M1 — Data Engineer

- [ ] Implement **data drift detection** on incoming Oracle features using Evidently AI
- [ ] Build automated data quality report generation (daily HTML reports emailed to the team)
- [ ] Set up archival and retention policy for processed data (Azure lifecycle management)
- [ ] Monitor feature store freshness — alert if features are stale (>48h without update)
- [ ] Document the full data engineering architecture with flow diagrams

### 👤 M2 — ML Engineer

- [ ] Implement **model performance monitoring**: track prediction vs. actual outcomes monthly
- [ ] Set up automated retraining pipeline — triggers when model accuracy drops below threshold
- [ ] Implement concept drift detection for supplier behavior patterns
- [ ] Build A/B testing framework: compare new model version vs. current champion model
- [ ] Document model versioning strategy and rollback procedures

### 👤 M3 — RAG Engineer

- [ ] Monitor RAG answer quality: track user feedback (thumbs up/down) and relevance scores
- [ ] Implement embedding refresh pipeline — update vector index weekly with new documents
- [ ] Add RAG guardrails: hallucination detection, out-of-scope query handling
- [ ] Build an admin panel for knowledge base management (add/update/delete documents)
- [ ] Measure business impact: track resolution time reduction vs. pre-RAG baseline

### 👤 M4 — MLOps & Cloud

- [ ] Deploy **MLflow** on Azure (managed MLflow on Azure ML)
- [ ] Implement **model lineage** tracking: data version → feature version → model version
- [ ] Set up Grafana dashboard for real-time system metrics (latency, throughput, error rates)
- [ ] Configure automated retraining pipelines as Azure ML Pipelines with approval gates
- [ ] Conduct a full MLOps review: document the entire lifecycle from data to production

### 👤 M5 — AI Product & XAI

- [ ] Build the **ProcureIQ Streamlit Dashboard** with the following pages:
  - [ ] 📊 **Supplier Leaderboard**: top-ranked suppliers per category with score breakdown
  - [ ] 🔍 **Recommendation Explainer**: SHAP waterfall chart + "Why this supplier?" narrative
  - [ ] 📈 **Demand Forecast View**: predicted vs. actual quantities with confidence bands
  - [ ] 💬 **AI Procurement Assistant**: embedded RAG chatbot interface
  - [ ] 🕵️ **Agent Activity Log**: real-time feed of agentic AI decisions and rationale
- [ ] Implement role-based access: Buyer view vs. Manager view vs. Admin view
- [ ] Add PDF export of procurement recommendation memo generated by the AI agent

---

## 📍 Milestone 5 — Final Documentation & Presentation

> **Goal:** Polish, document, and deliver a world-class project demo.

---

### 👤 M1 — Data Engineer

- [ ] Write comprehensive **Data Engineering Architecture Document** (10+ pages)
- [ ] Create data flow diagrams (Oracle → ETL → Feature Store → Models) using draw.io
- [ ] Document all ETL jobs, schedules, dependencies, and failure handling
- [ ] Prepare a live demo of the data pipeline running end-to-end
- [ ] Write the data engineering section of the final project report

### 👤 M2 — ML Engineer

- [ ] Write **Model Cards** for Supplier Scoring and Demand Forecasting models
- [ ] Prepare the Model Development & Evaluation section of the final report
- [ ] Create comparison tables: baseline vs. ML model vs. historical human expert decisions
- [ ] Prepare a live demo: input a new purchase request → watch the model rank suppliers in real time
- [ ] Propose future improvements: multi-objective optimization, reinforcement learning for supplier selection

### 👤 M3 — RAG Engineer

- [ ] Write **RAG System Architecture Document** including retrieval pipeline diagrams
- [ ] Evaluate final RAG performance against the 25+ question benchmark dataset
- [ ] Prepare live chatbot demo: answer 5 challenging procurement questions live
- [ ] Document prompt engineering strategies and their impact on answer quality
- [ ] Write the NLP & RAG section of the final project report

### 👤 M4 — MLOps & Cloud

- [ ] Write **MLOps Runbook**: step-by-step operational guide for the production system
- [ ] Prepare the Cloud Architecture section of the final report with Azure cost estimates
- [ ] Document all CI/CD pipelines, deployment procedures, and rollback steps
- [ ] Create a system reliability report: uptime, latency SLAs, incident logs during testing
- [ ] Prepare a future roadmap: edge deployment, Oracle native integration, multi-tenant SaaS

### 👤 M5 — AI Product & XAI

- [ ] Write the **Executive Summary** of the full project (2-page business brief)
- [ ] Prepare the final **10-minute presentation deck** (max 15 slides)
- [ ] Record a **3-minute demo video** showcasing the full ProcureIQ workflow end-to-end
- [ ] Collect and document team retrospective: lessons learned, technical challenges, business impact
- [ ] Submit all deliverables to the project portal and tag the final GitHub release `v1.0.0`

---

## 📁 Repository Structure

```
procureiq/
├── 📂 data/
│   ├── raw/                    # Oracle ERP exports
│   ├── processed/              # Cleaned & feature-engineered data
│   └── knowledge_base/         # RAG document corpus
├── 📂 src/
│   ├── data_engineering/       # ETL pipelines, feature store
│   ├── models/
│   │   ├── supplier_scoring/   # XGBoost / RF supplier model
│   │   ├── demand_forecast/    # Prophet / LSTM forecasting
│   │   └── rag_pipeline/       # LangChain RAG chatbot
│   ├── agents/                 # AutoGen / LangGraph agentic layer
│   ├── api/                    # FastAPI endpoints
│   └── dashboard/              # Streamlit app
├── 📂 mlflow/                  # MLflow tracking configs
├── 📂 infra/                   # Azure ARM / Bicep IaC
├── 📂 tests/                   # Unit + integration tests
├── 📂 docs/                    # Architecture diagrams, model cards
├── 📂 notebooks/               # EDA + experimentation notebooks
├── .github/workflows/          # CI/CD pipelines
├── docker-compose.yml
├── requirements.txt
└── README.md
```

---

## 🚀 Quick Start

```bash
# 1. Clone the repository
git clone https://github.com/your-org/procureiq.git
cd procureiq

# 2. Create virtual environment
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # Linux/Mac

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set environment variables
cp .env.example .env
# Fill in: AZURE_CONNECTION_STRING, OPENAI_API_KEY, ORACLE_DB_URL ...

# 5. Run the data pipeline
python src/data_engineering/pipeline.py --mode=full

# 6. Launch the dashboard
streamlit run src/dashboard/app.py

# 7. Start the API server
uvicorn src.api.main:app --reload --port 8000
```

---

## 📊 Expected Outcomes & Business Impact

| Metric | Baseline | ProcureIQ Target |
|---|---|---|
| Supplier Selection Time | 2–4 hours (manual) | < 5 minutes (AI-assisted) |
| Price Optimization | Price-only selection | 7-KPI scoring → ~8–15% cost reduction |
| On-Time Delivery Rate | ~72% (historical avg) | > 85% (ML-guided selection) |
| Procurement Query Resolution | 30–60 min search | < 30 seconds (RAG chatbot) |
| Demand Forecast Accuracy (MAPE) | N/A (no forecasting) | < 12% MAPE across categories |
| Decision Explainability | 0% | 100% (SHAP per recommendation) |

---

## 🤝 Team Members

| Name | Role | GitHub |
|---|---|---|
| TBD | Data Engineer | @member1 |
| TBD | ML Engineer | @member2 |
| TBD | RAG Engineer | @member3 |
| TBD | MLOps & Cloud | @member4 |
| TBD | AI Product & XAI | @member5 |

---

## 📜 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

<div align="center">

**Built with ❤️ as a Microsoft Machine Learning DEPI Graduation Project**

*Combining Oracle ERP domain expertise with state-of-the-art ML, RAG, Data Engineering, and Agentic AI*

</div>
]]>

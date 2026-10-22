# 🧠 ProcureIQ
### Intelligent Procurement Intelligence System

> Transforming Oracle ERP procurement workflows with AI-driven supplier scoring,  
> RAG-powered decision support, demand forecasting, and autonomous agentic orchestration.

<br>

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![Azure ML](https://img.shields.io/badge/Azure_ML-Cloud_Native-0089D6?style=flat-square&logo=microsoft-azure&logoColor=white)](https://azure.microsoft.com)
[![Oracle](https://img.shields.io/badge/Oracle-ERP_Integration-F80000?style=flat-square&logo=oracle&logoColor=white)](https://oracle.com)
[![LangChain](https://img.shields.io/badge/RAG-LangChain_+_VectorDB-6E40C9?style=flat-square)](https://langchain.com)
[![MLflow](https://img.shields.io/badge/MLflow-Model_Registry-0194E2?style=flat-square&logo=mlflow&logoColor=white)](https://mlflow.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow?style=flat-square)](LICENSE)

<br>

---

## 📌 Table of Contents

1. [Project Vision](#-project-vision)
2. [The Business Case](#-the-business-case)
3. [System Architecture](#-system-architecture)
4. [Technology Stack](#-technology-stack)
5. [Team Roles](#-team-roles)
6. [Milestone 1 — Data Collection & Exploration](#-milestone-1--data-collection--exploration)
7. [Milestone 2 — Model Development & Evaluation](#-milestone-2--model-development--evaluation)
8. [Milestone 3 — Cloud Deployment & Agentic AI](#-milestone-3--cloud-deployment--agentic-ai)
9. [Milestone 4 — MLOps, Monitoring & Dashboard](#-milestone-4--mlops-monitoring--dashboard)
10. [Milestone 5 — Final Documentation & Presentation](#-milestone-5--final-documentation--presentation)
11. [Repository Structure](#-repository-structure)
12. [Quick Start](#-quick-start)
13. [Expected Business Impact](#-expected-business-impact)

<br>

---

## 🌟 Project Vision

**ProcureIQ** is a **production-grade intelligent procurement system** built on top of a real **Oracle ERP procurement lifecycle**, solving a genuine business problem:

> *"How do we select the best supplier — intelligently, transparently, and automatically?"*

The full procurement cycle — **Purchase Request → Purchase Order → Supplier Selection → Delivery → Payment Memo** — is traditionally manual, slow, and price-biased.

ProcureIQ replaces guesswork with a unified AI platform that:

- 🤖 **Scores & ranks suppliers** using ML models trained on 7+ behavioral KPIs
- 📦 **Forecasts demand** so teams know *what to order, how much, and when*
- 💬 **Answers procurement questions** via a RAG chatbot trained on contracts & policies
- 📊 **Explains every recommendation** with SHAP-powered explainability dashboards
- 🕵️ **Orchestrates the full workflow** autonomously using an Agentic AI pipeline

<br>

---

## 🏆 The Business Case

| Pain Point | Current Reality | ProcureIQ Solution |
|---|---|---|
| Supplier Selection | Manual, price-only judgment | ML Scoring Model with 7+ KPIs |
| Purchase Forecasting | Spreadsheets / guesswork | Time-series + ML demand forecasting |
| Policy & Contract Queries | Hours of document search | RAG Chatbot — instant answers |
| Decision Transparency | "Trust the buyer" | SHAP Explainability per recommendation |
| End-to-End Workflow | Human bottlenecks | Agentic AI orchestration pipeline |

<br>

---

## 🧩 System Architecture

```
┌──────────────────────────────────────────────────────────┐
│                   Oracle ERP Data Layer                   │
│  Purchase Requests · POs · Invoices · Delivery Receipts  │
└────────────────────────┬─────────────────────────────────┘
                         │
               ┌─────────▼─────────┐
               │  Data Engineering  │
               │  ETL · Feature     │
               │  Store · Data Lake │
               └─────────┬─────────┘
        ┌────────────────┼────────────────┐
        │                │                │
┌───────▼───────┐ ┌──────▼──────┐ ┌──────▼──────┐
│ ML Supplier   │ │   Demand    │ │     RAG     │
│ Scoring Model │ │  Forecast   │ │   Chatbot   │
│ XGBoost / RF  │ │ Prophet /   │ │  LangChain  │
│               │ │    LSTM     │ │  VectorDB   │
└───────┬───────┘ └──────┬──────┘ └──────┬──────┘
        │                │                │
        └────────────────▼────────────────┘
                         │
               ┌─────────▼─────────┐
               │   Agentic AI      │
               │  AutoGen /        │
               │  LangGraph        │
               └─────────┬─────────┘
                         │
               ┌─────────▼─────────┐
               │  Dashboard & API  │
               │  Streamlit        │
               │  FastAPI · PowerBI│
               └───────────────────┘
```

<br>

---

## 🛠️ Technology Stack

| Layer | Technologies |
|---|---|
| **Data Engineering** | Python, Pandas, Azure Data Factory, Azure Data Lake |
| **Feature Store** | Feast / Azure ML Feature Store |
| **ML Models** | XGBoost, Random Forest, LightGBM, Prophet, LSTM |
| **RAG Pipeline** | LangChain, Azure Cognitive Search, OpenAI Embeddings |
| **Agentic AI** | AutoGen / LangGraph, Tool-use Agents |
| **Model Tracking** | MLflow, Azure ML Model Registry |
| **Explainability** | SHAP, LIME |
| **API Layer** | FastAPI, Docker |
| **Dashboard** | Streamlit, Power BI, Grafana |
| **Cloud Platform** | Azure ML, Azure Functions, Azure Monitor |

<br>

---

## 👥 Team Roles

| Member | Role | Primary Responsibility |
|---|---|---|
| **M1** | Data Engineer | ETL pipelines, Feature Store, Data Lake |
| **M2** | ML Engineer | Supplier Scoring Model, Demand Forecasting |
| **M3** | RAG Engineer | Chatbot, Vector Search, LLM Integration |
| **M4** | MLOps & Cloud | Azure Deployment, CI/CD, Monitoring |
| **M5** | AI Product & XAI | Dashboard, SHAP Explainability, Agentic AI |

<br>

---

## 📍 Milestone 1 — Data Collection & Exploration

> **Goal:** Build the data foundation — ingest Oracle ERP data, clean it, engineer features, and produce a full EDA report.

<br>

### 👤 M1 — Data Engineer

- [ ] Design the Oracle ERP extraction schema (Purchase Requests, POs, Receipts, Invoices)
- [ ] Write Python ETL scripts to extract, transform, and load data into Azure Data Lake
- [ ] Implement data validation rules (null checks, type enforcement, duplicate detection)
- [ ] Build a **Bronze → Silver → Gold** pipeline (raw → cleaned → enriched)
- [ ] Create a data dictionary documenting every field and its business meaning

<br>

### 👤 M2 — ML Engineer

- [ ] Profile raw supplier data — identify key KPI fields (price, quality, delivery rate, return rate)
- [ ] Engineer supplier-level features: rolling 30 / 90 / 180-day averages per supplier per category
- [ ] Handle missing and imbalanced data (imputation strategies, outlier detection)
- [ ] Create the **Supplier Performance Score** ground-truth label from historical data
- [ ] Generate a comprehensive EDA report with correlation heatmaps and distribution plots

<br>

### 👤 M3 — RAG Engineer

- [ ] Collect the procurement knowledge base: policies, contracts, supplier FAQs, ERP documentation
- [ ] Preprocess text corpus: tokenization, chunking, metadata tagging
- [ ] Perform EDA on text data: query frequency, document lengths, topic modeling
- [ ] Set up Azure Blob Storage for raw document storage with version control
- [ ] Define a retrieval evaluation dataset (25+ question-answer pairs from domain experts)

<br>

### 👤 M4 — MLOps & Cloud

- [ ] Set up Azure Resource Group, Data Lake Gen2, and Key Vault secrets
- [ ] Configure Azure Data Factory pipelines for automated Oracle data ingestion
- [ ] Implement data versioning and lineage tracking using Azure ML datasets
- [ ] Set up Git repository structure with branching strategy (`main / develop / feature/*`)
- [ ] Create CI pipeline skeleton (GitHub Actions / Azure DevOps) for linting and testing

<br>

### 👤 M5 — AI Product & XAI

- [ ] Define business KPIs — what does a "good supplier recommendation" look like?
- [ ] Map the full procurement process flow and identify all AI decision touchpoints
- [ ] Design dashboard wireframes (Streamlit / Power BI layout mockups)
- [ ] Set up project management board (GitHub Projects) and track all team tasks
- [ ] Write the project proposal document: problem statement, scope, expected outcomes

<br>

---

## 📍 Milestone 2 — Model Development & Evaluation

> **Goal:** Build, train, and evaluate all core ML models — Supplier Scoring, Demand Forecasting, and RAG Pipeline.

<br>

### 👤 M1 — Data Engineer

- [ ] Build the **Feature Store** — centralized repository for all engineered features (online + offline)
- [ ] Implement feature pipelines that recompute supplier KPIs on new data weekly
- [ ] Create train / validation / test splits with temporal awareness (no data leakage)
- [ ] Build the demand forecasting dataset: aggregate historical PO quantities by category/month
- [ ] Document all feature definitions, computation logic, and update schedules

<br>

### 👤 M2 — ML Engineer

- [ ] Train **Supplier Scoring Model**: XGBoost, Random Forest, LightGBM — compare all results
- [ ] Train **Demand Forecasting Model**: Prophet (baseline) → LSTM (seasonality capture)
- [ ] Evaluate supplier model: Precision@K, NDCG, ranking correlation vs. actual outcomes
- [ ] Evaluate forecast model: MAPE, RMSE, MAE across item categories
- [ ] Perform hyperparameter tuning using Optuna / Bayesian optimization

<br>

### 👤 M3 — RAG Engineer

- [ ] Create vector embeddings for the knowledge base (OpenAI / Sentence-Transformers)
- [ ] Set up the vector database: Azure Cognitive Search or ChromaDB / FAISS
- [ ] Build the RAG pipeline: retriever → re-ranker → LLM generation (LangChain)
- [ ] Evaluate RAG quality: BLEU, ROUGE, faithfulness score, answer relevance
- [ ] Fine-tune retrieval: test hybrid search (keyword + semantic) vs. dense-only

<br>

### 👤 M4 — MLOps & Cloud

- [ ] Set up **MLflow** tracking server for all experiments (parameters, metrics, artifacts)
- [ ] Log all model training runs with reproducible YAML-based configurations
- [ ] Register best model versions in Azure ML Model Registry
- [ ] Implement cross-validation with proper time-series fold strategy
- [ ] Write automated tests for feature pipelines (pytest + Great Expectations)

<br>

### 👤 M5 — AI Product & XAI

- [ ] Integrate **SHAP** explanations into the Supplier Scoring Model output
- [ ] Generate SHAP summary plots, force plots, and waterfall charts per recommendation
- [ ] Design the "Why this supplier?" explanation card for the dashboard UI
- [ ] Compare ML supplier ranking vs. historical human decisions — identify bias patterns
- [ ] Create a **Model Card** documenting fairness, limitations, and intended use

<br>

---

## 📍 Milestone 3 — Cloud Deployment & Agentic AI

> **Goal:** Deploy all models as production-ready Azure APIs and build the Agentic AI orchestration layer.

<br>

### 👤 M1 — Data Engineer

- [ ] Productionize feature pipelines with scheduling via Azure Data Factory triggers
- [ ] Build a real-time feature serving endpoint for online inference (< 100ms supplier lookup)
- [ ] Implement incremental data loading — only process new transactions since the last run
- [ ] Set up data quality monitoring alerts (row count drops, null spikes, schema drift)
- [ ] Create full data lineage documentation from Oracle source to model features

<br>

### 👤 M2 — ML Engineer

- [ ] Containerize the Supplier Scoring model with Docker (FastAPI inference server)
- [ ] Deploy model to **Azure Container Instances** (ACI) as a REST endpoint
- [ ] Build the forecast API: given item category + horizon → return predicted quantities + confidence intervals
- [ ] Implement an ensemble approach: combine XGBoost scores with forecast signals for richer ranking
- [ ] Stress-test the inference API: latency, throughput, and memory profiling

<br>

### 👤 M3 — RAG Engineer

- [ ] Deploy the RAG chatbot backend as Azure App Service (FastAPI)
- [ ] Integrate chatbot with the procurement domain — e.g. *"Which supplier delivered on time for Category X last quarter?"*
- [ ] Add **tool-use capability**: chatbot can query the live ML scoring API and include live scores in answers
- [ ] Secure the chatbot endpoint with Azure AD authentication
- [ ] Implement conversation memory: support multi-turn procurement Q&A sessions

<br>

### 👤 M4 — MLOps & Cloud

- [ ] Set up **Azure ML Managed Endpoints** for scalable model serving
- [ ] Implement blue/green deployment strategy for zero-downtime model updates
- [ ] Configure auto-scaling rules for inference endpoints (CPU/request-based)
- [ ] Set up Azure Monitor alerts for endpoint latency, error rates, and throughput
- [ ] Create Infrastructure-as-Code using ARM templates / Bicep for all Azure resources

<br>

### 👤 M5 — AI Product & XAI

- [ ] Build the **Agentic AI Orchestrator** using AutoGen / LangGraph with 4 agents:
  - [ ] **Agent 1 — Procurement Analyst:** reads new purchase requests from the system
  - [ ] **Agent 2 — Supplier Scout:** calls ML scoring API and returns top-K ranked suppliers
  - [ ] **Agent 3 — Forecast Checker:** validates if stock levels require urgent ordering
  - [ ] **Agent 4 — Report Writer:** synthesizes findings into a procurement recommendation memo
- [ ] Implement agent-to-agent communication protocol with error handling and retries
- [ ] Add a human-in-the-loop checkpoint: agent pauses for manager approval before finalizing

<br>

---

## 📍 Milestone 4 — MLOps, Monitoring & Dashboard

> **Goal:** Enable continuous monitoring, automated retraining, and deliver the full explainability dashboard.

<br>

### 👤 M1 — Data Engineer

- [ ] Implement **data drift detection** on incoming Oracle features using Evidently AI
- [ ] Build automated data quality report generation (daily HTML reports sent to the team)
- [ ] Set up archival and retention policy for processed data (Azure lifecycle management)
- [ ] Monitor feature store freshness — alert if features are stale (> 48h without update)
- [ ] Document the full data engineering architecture with flow diagrams

<br>

### 👤 M2 — ML Engineer

- [ ] Implement **model performance monitoring**: track prediction vs. actual outcomes monthly
- [ ] Set up automated retraining pipeline — triggers when model accuracy drops below threshold
- [ ] Implement concept drift detection for supplier behavior patterns
- [ ] Build an A/B testing framework: compare new model version vs. current champion model
- [ ] Document model versioning strategy and rollback procedures

<br>

### 👤 M3 — RAG Engineer

- [ ] Monitor RAG answer quality: track user feedback (thumbs up/down) and relevance scores
- [ ] Implement embedding refresh pipeline — update vector index weekly with new documents
- [ ] Add RAG guardrails: hallucination detection and out-of-scope query handling
- [ ] Build an admin panel for knowledge base management (add / update / delete documents)
- [ ] Measure business impact: track resolution time reduction vs. pre-RAG baseline

<br>

### 👤 M4 — MLOps & Cloud

- [ ] Deploy **MLflow** on Azure (managed MLflow via Azure ML)
- [ ] Implement **model lineage** tracking: data version → feature version → model version
- [ ] Set up Grafana dashboard for real-time system metrics (latency, throughput, error rates)
- [ ] Configure automated retraining pipelines as Azure ML Pipelines with approval gates
- [ ] Conduct a full MLOps review and document the entire lifecycle from data to production

<br>

### 👤 M5 — AI Product & XAI

Build the **ProcureIQ Streamlit Dashboard** with 5 dedicated pages:

- [ ] 📊 **Supplier Leaderboard** — top-ranked suppliers per category with full score breakdown
- [ ] 🔍 **Recommendation Explainer** — SHAP waterfall chart + "Why this supplier?" narrative
- [ ] 📈 **Demand Forecast View** — predicted vs. actual quantities with confidence bands
- [ ] 💬 **AI Procurement Assistant** — embedded RAG chatbot interface
- [ ] 🕵️ **Agent Activity Log** — real-time feed of all agentic AI decisions and rationale

Additional tasks:
- [ ] Implement role-based access: Buyer view / Manager view / Admin view
- [ ] Add PDF export of the AI-generated procurement recommendation memo

<br>

---

## 📍 Milestone 5 — Final Documentation & Presentation

> **Goal:** Polish, document, and deliver a world-class project demo.

<br>

### 👤 M1 — Data Engineer

- [ ] Write the **Data Engineering Architecture Document** (10+ pages)
- [ ] Create data flow diagrams (Oracle → ETL → Feature Store → Models) using draw.io
- [ ] Document all ETL jobs, schedules, dependencies, and failure handling procedures
- [ ] Prepare a live demo of the data pipeline running end-to-end
- [ ] Write the data engineering section of the final project report

<br>

### 👤 M2 — ML Engineer

- [ ] Write **Model Cards** for the Supplier Scoring and Demand Forecasting models
- [ ] Prepare the Model Development & Evaluation section of the final report
- [ ] Create comparison tables: baseline vs. ML model vs. historical human expert decisions
- [ ] Demo: input a new purchase request → watch the model rank suppliers in real time
- [ ] Propose future improvements: multi-objective optimization, reinforcement learning

<br>

### 👤 M3 — RAG Engineer

- [ ] Write the **RAG System Architecture Document** with retrieval pipeline diagrams
- [ ] Evaluate final RAG performance against the 25+ question benchmark dataset
- [ ] Demo: answer 5 challenging live procurement questions using the chatbot
- [ ] Document prompt engineering strategies and their impact on answer quality
- [ ] Write the NLP & RAG section of the final project report

<br>

### 👤 M4 — MLOps & Cloud

- [ ] Write the **MLOps Runbook**: step-by-step operational guide for the production system
- [ ] Prepare the Cloud Architecture section of the final report with Azure cost estimates
- [ ] Document all CI/CD pipelines, deployment procedures, and rollback steps
- [ ] Create a system reliability report: uptime, latency SLAs, incident logs during testing
- [ ] Propose a future roadmap: edge deployment, Oracle native integration, multi-tenant SaaS

<br>

### 👤 M5 — AI Product & XAI

- [ ] Write the **Executive Summary** — 2-page business brief for non-technical stakeholders
- [ ] Prepare the final **10-minute presentation deck** (max 15 slides)
- [ ] Record a **3-minute demo video** showcasing the full ProcureIQ workflow end-to-end
- [ ] Document team retrospective: lessons learned, technical challenges, and business impact
- [ ] Submit all deliverables and tag the final GitHub release `v1.0.0`

<br>

---

## 📁 Repository Structure

```
procureiq/
├── data/
│   ├── raw/                  # Oracle ERP exports
│   ├── processed/            # Cleaned & feature-engineered data
│   └── knowledge_base/       # RAG document corpus
│
├── src/
│   ├── data_engineering/     # ETL pipelines, feature store logic
│   ├── models/
│   │   ├── supplier_scoring/ # XGBoost / RF supplier ranking model
│   │   ├── demand_forecast/  # Prophet / LSTM forecasting model
│   │   └── rag_pipeline/     # LangChain RAG chatbot
│   ├── agents/               # AutoGen / LangGraph agentic layer
│   ├── api/                  # FastAPI endpoints
│   └── dashboard/            # Streamlit app (5 pages)
│
├── mlflow/                   # MLflow tracking configurations
├── infra/                    # Azure ARM / Bicep IaC templates
├── tests/                    # Unit + integration tests
├── docs/                     # Architecture diagrams, model cards
├── notebooks/                # EDA + experimentation notebooks
├── .github/workflows/        # CI/CD pipelines
├── docker-compose.yml
├── requirements.txt
└── README.md
```

<br>

---

## 🚀 Quick Start

**1. Clone the repository**

```bash
git clone https://github.com/Yosef-Ibrahim/DEPI-Graduation-Project.git
cd DEPI-Graduation-Project
```

**2. Create and activate a virtual environment**

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# Linux / Mac
source .venv/bin/activate
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Configure environment variables**

```bash
cp .env.example .env
# Edit .env and fill in:
# AZURE_CONNECTION_STRING, OPENAI_API_KEY, ORACLE_DB_URL ...
```

**5. Run the data pipeline**

```bash
python src/data_engineering/pipeline.py --mode=full
```

**6. Launch the dashboard**

```bash
streamlit run src/dashboard/app.py
```

**7. Start the API server**

```bash
uvicorn src.api.main:app --reload --port 8000
```

<br>

---

## 📊 Expected Business Impact

| Metric | Baseline | ProcureIQ Target |
|---|---|---|
| Supplier Selection Time | 2–4 hours (manual) | < 5 minutes (AI-assisted) |
| Cost Optimization | Price-only selection | ~8–15% estimated cost reduction via 7-KPI scoring |
| On-Time Delivery Rate | ~72% (historical avg) | > 85% (ML-guided selection) |
| Procurement Query Resolution | 30–60 min document search | < 30 seconds (RAG chatbot) |
| Demand Forecast Accuracy (MAPE) | N/A — no forecasting in use | < 12% MAPE across categories |
| Decision Explainability | 0% | 100% (SHAP explanation per recommendation) |

<br>

---

## 🤝 Team Members

| Name | Role | GitHub |
|---|---|---|
| TBD | Data Engineer | — |
| TBD | ML Engineer | — |
| TBD | RAG Engineer | — |
| TBD | MLOps & Cloud | — |
| TBD | AI Product & XAI | — |

<br>

---

## 📜 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

<br>

---

<div align="center">

Built with ❤️ as a **Microsoft Machine Learning DEPI Graduation Project**

*Combining Oracle ERP domain expertise with ML · RAG · Data Engineering · Agentic AI*

</div>

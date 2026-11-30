# 🌍 EcoScan Pro
### AI-Powered Green Marketplace Intelligence Platform

> A two-sided AI platform: **small business owners & kiosk owners** discover what products to stock and what's trending —  
> while **suppliers & companies** get ML-powered demand forecasting, smart procurement scoring, and carbon-aware supply chain intelligence.  
> Both sides chat with a RAG-powered AI assistant. All powered by sustainability data.

<br>

[![React Native](https://img.shields.io/badge/React_Native-Expo-61DAFB?style=flat-square&logo=react&logoColor=black)](https://expo.dev)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![Node.js](https://img.shields.io/badge/Node.js-Express-339933?style=flat-square&logo=node.js&logoColor=white)](https://nodejs.org)
[![LangChain](https://img.shields.io/badge/RAG-LangChain_+_VectorDB-6E40C9?style=flat-square)](https://langchain.com)
[![Azure ML](https://img.shields.io/badge/Azure_ML-Cloud_Native-0089D6?style=flat-square&logo=microsoft-azure&logoColor=white)](https://azure.microsoft.com)
[![MLflow](https://img.shields.io/badge/MLflow-Model_Registry-0194E2?style=flat-square&logo=mlflow&logoColor=white)](https://mlflow.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow?style=flat-square)](LICENSE)

<br>

---

## 📌 Table of Contents

1. [Project Vision](#-project-vision)
2. [The Two User Worlds](#-the-two-user-worlds)
3. [How the Two Sides Connect](#-how-the-two-sides-connect)
4. [💰 Green Partner Program — Revenue Model](#-green-partner-program--revenue-model)
5. [System Architecture](#-system-architecture)
6. [ML & AI Components](#-ml--ai-components)
7. [Technology Stack](#-technology-stack)
8. [Team Roles](#-team-roles)
9. [Milestone 1 — Data Collection & Exploration](#-milestone-1--data-collection--exploration)
10. [Milestone 2 — Model Development & Evaluation](#-milestone-2--model-development--evaluation)
11. [Milestone 3 — Cloud Deployment & Agentic AI](#-milestone-3--cloud-deployment--agentic-ai)
12. [Milestone 4 — MLOps, Monitoring & Dashboard](#-milestone-4--mlops-monitoring--dashboard)
13. [Milestone 5 — Final Documentation & Presentation](#-milestone-5--final-documentation--presentation)
14. [Repository Structure](#-repository-structure)
15. [Quick Start](#-quick-start)
16. [Expected Business Impact](#-expected-business-impact)

<br>

---

## 🌟 Project Vision

**EcoScan Pro** is not just a product scanner — it's a **full AI intelligence layer** for the Egyptian market economy, built for two kinds of people who have never had smart tools built for them:

> 🛒 **The kiosk owner in Maadi** who doesn't know if he should stock Juhayna or Almarai this month.  
> 🏭 **The FMCG supplier in 10th of Ramadan** who doesn't know which retailers to prioritize or how to predict demand spikes.

EcoScan Pro solves both problems — sustainably.

The platform merges three powerful ideas:

- ♻️ **EcoScan DNA** — carbon footprint scanning, eco-coins gamification, green product alternatives, AI-powered product analysis
- 🧠 **Market Intelligence** — ML models that predict what products are trending, what to stock, and when demand will spike
- 🏢 **Supplier Intelligence** — procurement scoring, supplier ranking, demand forecasting, and contract-aware RAG chatbot

The result is a **green, data-driven, AI-native marketplace platform** where sustainability meets smart commerce.

<br>

---

## 👥 The Two User Worlds

### 🛒 World 1 — Consumers & Small Business Owners

*"What should I buy? What's selling? What's eco-friendly?"*

| Feature | Description |
|---|---|
| **Product Scanner** | Scan any product barcode or image → instant carbon score + eco-tier (A/B/C) |
| **AI Product Recommendations** | ML model suggests what products to stock based on season, location, and market trends |
| **Market Trend Feed** | Real-time insights: "Sunflower oil demand is up 34% in Cairo this week" |
| **Green Swap Suggestions** | AI-powered eco-friendly alternatives with local Egyptian brands |
| **RAG Chat Assistant** | Ask anything: *"Is Domty better than Almarai for the environment?"* *"What should I stock for Ramadan?"* |
| **Eco-Coins & Gamification** | Earn coins for choosing greener products, grow your virtual forest |
| **Streak & Challenges** | Daily eco-challenges with coin rewards |

<br>

### 🏭 World 2 — Suppliers & Companies

*"Where should I sell? Who should I supply? What will be in demand next month?"*

| Feature | Description |
|---|---|
| **Demand Forecasting** | ML time-series model predicts demand per product category per region (Prophet + LSTM) |
| **Retailer Scoring & Ranking** | Score potential retail partners on payment history, order volume, and reliability |
| **Market Penetration Map** | Visualize which areas are underserved for your product categories |
| **Carbon Supply Chain Tracker** | Track and report the carbon footprint of your full distribution chain |
| **RAG Procurement Assistant** | Chat with AI trained on contracts, pricing history, and policy docs |
| **Agentic AI Pipeline** | Autonomous agents that generate weekly procurement reports and supplier recommendations |
| **B2B Dashboard** | KPI dashboard: top retailers, demand heatmaps, delivery performance, carbon score |

<br>

---

## 🔗 How the Two Sides Connect

The magic of EcoScan Pro is that **both sides feed each other**:

```
Small Business Owner scans product
        │
        ▼
Scan data → aggregated (anonymized) across thousands of users
        │
        ▼
ML Model learns: "Almarai Laban sells 3x more in October in Alexandria"
        │
        ▼
Supplier gets demand forecast: "Stock 40% more Almarai Laban in Alex next month"
        │
        ▼
Supplier ships to the right retailers at the right time
        │
        ▼
Small business owner gets a notification: "Almarai Laban is trending near you — stock up now"
```

> **One platform. Two sides. Powered by real behavior data.**

<br>

---

## 🧩 System Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         DATA SOURCES LAYER                               │
│  Product Scans · Market APIs · Egyptian FMCG Data · Oracle ERP History  │
└───────────────────────────┬─────────────────────────────────────────────┘
                            │
              ┌─────────────▼─────────────┐
              │     Data Engineering       │
              │  ETL · Feature Store       │
              │  Azure Data Lake           │
              └─────────────┬─────────────┘
         ┌──────────────────┼──────────────────┐
         │                  │                  │
┌────────▼────────┐ ┌───────▼───────┐ ┌───────▼────────┐
│   Product       │ │    Demand     │ │      RAG       │
│ Recommendation  │ │  Forecasting  │ │    Chatbot     │
│  ML Model       │ │  (Prophet +   │ │  (LangChain +  │
│  (Collab Filter │ │   LSTM)       │ │   VectorDB)    │
│  + XGBoost)     │ │               │ │                │
└────────┬────────┘ └───────┬───────┘ └───────┬────────┘
         │                  │                  │
         └──────────────────▼──────────────────┘
                            │
              ┌─────────────▼─────────────┐
              │      Agentic AI Layer      │
              │   AutoGen / LangGraph      │
              │  Market Trend Agent        │
              │  Procurement Scout Agent   │
              │  Eco Report Writer Agent   │
              └─────────────┬─────────────┘
                            │
         ┌──────────────────▼──────────────────┐
         │              API LAYER               │
         │    Node.js/Express + FastAPI (ML)    │
         └────────┬─────────────────┬──────────┘
                  │                 │
     ┌────────────▼──┐        ┌─────▼──────────┐
     │ 📱 Mobile App  │        │ 🖥️  B2B Portal  │
     │ React Native   │        │ Streamlit /    │
     │ (Consumer Side)│        │ Power BI       │
     │ EcoScan UI    │        │ (Supplier Side)│
     └────────────────┘        └────────────────┘
```

<br>

---

## 🤖 ML & AI Components

### 1. 🛍️ Product Recommendation Model
> *"What should this kiosk owner stock next week?"*

- **Type:** Collaborative Filtering + Content-Based Hybrid
- **Input:** User scan history, location, season, category preferences, trending scores
- **Output:** Top-10 recommended products to stock with confidence scores
- **Algorithm:** Matrix Factorization + XGBoost ranking layer

<br>

### 2. 📈 Market Trend Forecasting Model
> *"What products will spike in demand in Cairo next month?"*

- **Type:** Time-Series Forecasting
- **Input:** Aggregated scan data, sales history, seasonal patterns, regional data
- **Output:** Demand forecast per product category per region (7-day / 30-day / 90-day horizons)
- **Algorithm:** Prophet (baseline) → LSTM (captures non-linear seasonality)

<br>

### 3. 🏭 Supplier Intelligence Model
> *"Which retailers should I prioritize for distribution?"*

- **Type:** Multi-KPI Scoring & Ranking
- **Input:** Payment history, order volume, delivery reliability, return rates, geo-coverage
- **Output:** Retailer Score (0–100) + Ranking with SHAP explanation per score
- **Algorithm:** XGBoost + SHAP explainability

<br>

### 4. ♻️ Carbon Footprint ML Model
> *"What's the carbon score of this product — even without a database entry?"*

- **Type:** Regression / Classification
- **Input:** Product category, weight, packaging type, origin, ingredients, supply chain distance
- **Output:** Carbon score in kg CO₂e + Eco-Tier (A/B/C) + Confidence badge
- **Algorithm:** Gradient Boosting Regressor (replaces/augments current Gemini-only scoring)

<br>

### 5. 💬 RAG AI Assistant (Two Personalities)
> *Consumer:* "Is Domty Cheese better for the environment than Spreadable President?"  
> *Supplier:* "What's the average delivery reliability for retailers in Alexandria?"

- **Type:** Retrieval-Augmented Generation
- **Knowledge Base:** Product database, sustainability reports, Egyptian market data, contracts, pricing history, FMCG trends
- **Stack:** LangChain + ChromaDB / Azure Cognitive Search + GPT-4o / Gemini
- **Routing:** System detects user type → routes to Consumer RAG or Supplier RAG persona

<br>

### 6. 🕵️ Agentic AI Pipeline
> Runs autonomously every week to generate intelligence reports

- **Agent 1 — Market Watcher:** scans aggregated scan data → identifies trending products
- **Agent 2 — Demand Forecaster:** runs the forecasting model → generates regional demand alerts
- **Agent 3 — Supplier Scout:** scores and ranks retailers for each supplier → generates target list
- **Agent 4 — Eco Report Writer:** produces weekly carbon + market intelligence PDF/email report

<br>

---

## 🛠️ Technology Stack

| Layer | Technologies |
|---|---|
| **Mobile App** | React Native, Expo, Expo Router, TypeScript |
| **B2B Web Portal** | Streamlit / Power BI |
| **Backend API** | Node.js, Express.js, SQLite → PostgreSQL (production) |
| **ML Services** | Python, FastAPI, XGBoost, LightGBM, Prophet, LSTM |
| **RAG Pipeline** | LangChain, ChromaDB, Azure Cognitive Search, OpenAI / Gemini |
| **Agentic AI** | AutoGen / LangGraph |
| **Model Tracking** | MLflow, Azure ML Registry |
| **Explainability** | SHAP, LIME |
| **AI Vision** | Gemini Vision, Groq (key rotation) |
| **Cloud** | Azure ML, Azure Functions, Azure Data Lake |
| **Auth** | JWT, bcryptjs, Azure AD (B2B) |

<br>

---

## 👥 Team Roles

| Member | Role | Primary Responsibility |
|---|---|---|
| **M1** | Data Engineer | Data pipelines, Feature Store, product & market data ingestion |
| **M2** | ML Engineer | Recommendation model, Demand Forecasting, Carbon ML model |
| **M3** | RAG Engineer | Dual-persona chatbot, vector search, knowledge base |
| **M4** | MLOps & Backend | Node.js API, Azure deployment, CI/CD, monitoring |
| **M5** | Frontend & XAI | React Native app (both user flows), SHAP dashboard, Agentic AI |

<br>

---

## 📍 Milestone 1 — Data Collection & Exploration

> **Goal:** Build the data foundation for both user sides — product data, market signals, supplier history, and the RAG knowledge base.

<br>

### 👤 M1 — Data Engineer

- [ ] Design the unified data schema for products, scans, users (consumers + suppliers), and market events
- [ ] Build ETL pipeline: ingest Egyptian FMCG product data (Open Food Facts + custom scrapers)
- [ ] Aggregate historical scan data from EcoScan hackathon MVP into the new feature store
- [ ] Collect regional sales signal data: import/export stats, market price indices per category
- [ ] Build a **Bronze → Silver → Gold** data pipeline (raw → cleaned → feature-enriched)

<br>

### 👤 M2 — ML Engineer

- [ ] Profile product scan data: frequency distributions, top-scanned categories, seasonal patterns
- [ ] Engineer features for the recommendation model: scan frequency, user location, product category affinity
- [ ] Engineer time-series features for demand forecasting: lag features, rolling means, seasonal decomposition
- [ ] Create the carbon footprint training dataset: product attributes → CO₂e labels from verified sources
- [ ] Produce a comprehensive EDA report: scan patterns, market trends, carbon score distributions

<br>

### 👤 M3 — RAG Engineer

- [ ] Collect Consumer knowledge base: product sustainability reports, Egyptian eco-alternatives database, FAQs
- [ ] Collect Supplier knowledge base: FMCG market reports, pricing history, retailer profiles, contracts
- [ ] Preprocess and chunk all text documents with metadata tagging (user_type, category, source)
- [ ] Perform EDA on text corpus: query frequency, document coverage, topic modeling
- [ ] Define two evaluation datasets: 20+ consumer Q&A pairs + 20+ supplier Q&A pairs

<br>

### 👤 M4 — MLOps & Backend

- [ ] Set up Azure Resource Group, Data Lake Gen2, and Key Vault for secrets management
- [ ] Migrate EcoScan SQLite schema to PostgreSQL for production scalability
- [ ] Implement user type routing: register as Consumer (email/phone) or Supplier (company + trade license)
- [ ] Set up Git branching strategy: `main / develop / feature/* / ml/*`
- [ ] Create GitHub Actions CI pipeline: lint, test, build checks on every PR

<br>

### 👤 M5 — Frontend & XAI

- [ ] Design the two app flows: Consumer onboarding vs. Supplier onboarding (different home screens)
- [ ] Create wireframes for all new screens: Market Trend Feed, Product Recommendations, B2B Dashboard
- [ ] Map all AI touchpoints in the app: where does ML output appear and how is it explained?
- [ ] Define gamification system for consumers: eco-coins rules, streak logic, challenge types
- [ ] Write the project proposal document: problem statement, dual-user model, expected outcomes

<br>

---

## 📍 Milestone 2 — Model Development & Evaluation

> **Goal:** Build and evaluate all five AI/ML models — recommendation, forecasting, carbon scoring, supplier intelligence, and RAG pipeline.

<br>

### 👤 M1 — Data Engineer

- [ ] Build the **Feature Store** — centralized features for both consumer and supplier models
- [ ] Implement incremental feature pipelines: recompute scan-based features daily
- [ ] Create train/validation/test splits with temporal awareness (no data leakage)
- [ ] Build the demand forecasting dataset: aggregate scan counts by product/category/region/week
- [ ] Document all feature definitions, computation logic, and freshness SLAs

<br>

### 👤 M2 — ML Engineer

- [ ] Train **Product Recommendation Model**: Matrix Factorization + XGBoost re-ranking layer
- [ ] Train **Market Trend Forecasting Model**: Prophet → LSTM — compare MAPE, RMSE, MAE
- [ ] Train **Carbon Footprint ML Model**: Gradient Boosting Regressor — evaluate MAE vs. verified scores
- [ ] Train **Supplier/Retailer Scoring Model**: XGBoost with 7 KPIs — Precision@K, NDCG
- [ ] Perform hyperparameter tuning using Optuna for all models

<br>

### 👤 M3 — RAG Engineer

- [ ] Create vector embeddings: OpenAI / Sentence-Transformers for both knowledge bases
- [ ] Set up vector database: ChromaDB (dev) + Azure Cognitive Search (production)
- [ ] Build the dual-persona RAG pipeline: Consumer persona + Supplier persona (LangChain)
- [ ] Implement user-type routing: detect user type from JWT → load correct RAG context
- [ ] Evaluate both RAG pipelines: BLEU, ROUGE, faithfulness score, answer relevance on test sets

<br>

### 👤 M4 — MLOps & Backend

- [ ] Integrate ML model outputs into Node.js Express API as new endpoints
- [ ] Set up MLflow tracking server for all Python model experiments
- [ ] Register best model versions in Azure ML Model Registry with versioned tags
- [ ] Write automated tests for all new API endpoints (extend existing 18-test suite)
- [ ] Implement API key rotation system (extend existing Groq/Gemini rotation) for new ML service

<br>

### 👤 M5 — Frontend & XAI

- [ ] Integrate SHAP into the Carbon Footprint model — show "Why is this product tier B?" breakdown
- [ ] Integrate SHAP into the Supplier Scoring model — show "Why did we rank this retailer #1?"
- [ ] Build the "AI Explanation Card" UI component — reusable across consumer and supplier views
- [ ] Compare ML product recommendations vs. manual buyer decisions — document bias patterns
- [ ] Create Model Cards for all 4 ML models (fairness, limitations, intended use)

<br>

---

## 📍 Milestone 3 — Cloud Deployment & Agentic AI

> **Goal:** Deploy all models as production APIs, build the dual-user app flows, and launch the Agentic AI pipeline.

<br>

### 👤 M1 — Data Engineer

- [ ] Productionize all feature pipelines with Azure Data Factory scheduled triggers
- [ ] Build a real-time feature serving endpoint: product recommendation features in < 100ms
- [ ] Implement incremental scan data ingestion — process only new scans since last run
- [ ] Set up data quality monitoring: alert on scan count drops, null spikes, schema drift
- [ ] Create full data lineage documentation: scan → feature → model → recommendation

<br>

### 👤 M2 — ML Engineer

- [ ] Containerize all ML models with Docker (FastAPI inference servers per model)
- [ ] Deploy to **Azure Container Instances**: recommendation, forecast, carbon, and scoring APIs
- [ ] Build the Trend API: `GET /api/trends?region=cairo&category=dairy&horizon=30d`
- [ ] Build the Recommendation API: `GET /api/recommend?user_id=&location=`
- [ ] Stress-test all inference APIs: latency < 200ms P99, throughput benchmarks

<br>

### 👤 M3 — RAG Engineer

- [ ] Deploy the dual-persona RAG chatbot backend as Azure App Service (FastAPI)
- [ ] Add **tool-use capability**: chatbot calls live ML APIs mid-conversation
  - Consumer: *"What's trending near me?"* → calls Trend API → returns live data in answer
  - Supplier: *"Score my top 5 retailers"* → calls Scoring API → returns ranked list in answer
- [ ] Implement conversation memory: multi-turn sessions with user-type context
- [ ] Secure endpoints: Consumer chatbot via JWT, Supplier chatbot via Azure AD
- [ ] Add RAG guardrails: hallucination detection, out-of-scope query handling

<br>

### 👤 M4 — MLOps & Backend

- [ ] Set up **Azure ML Managed Endpoints** for all ML model services
- [ ] Implement blue/green deployment for zero-downtime model updates
- [ ] Extend Node.js backend: new routes for trends, recommendations, B2B supplier scoring
- [ ] Configure auto-scaling rules on inference endpoints (CPU/request-based)
- [ ] Create Infrastructure-as-Code (Bicep) for all Azure resources

<br>

### 👤 M5 — Frontend & XAI

Build the **Consumer Mobile App** new screens (React Native):
- [ ] 📊 **Market Trend Feed** — trending products in your area with demand change % badges
- [ ] 🛍️ **Stock Recommendations** — "Top 10 products to stock this week" with AI reasoning
- [ ] 💬 **EcoScan AI Chat** — consumer RAG chatbot embedded in the app
- [ ] 🌱 **Eco Score Card** — SHAP breakdown of why a product got its carbon tier

Build the **Agentic AI Pipeline** (AutoGen / LangGraph):
- [ ] **Agent 1 — Market Watcher:** scans aggregated data weekly → detects trending products
- [ ] **Agent 2 — Demand Forecaster:** runs forecast model → generates regional alerts
- [ ] **Agent 3 — Supplier Scout:** scores retailers → generates ranked target list for each supplier
- [ ] **Agent 4 — Eco Report Writer:** compiles weekly green market intelligence PDF

<br>

---

## 📍 Milestone 4 — MLOps, Monitoring & Dashboard

> **Goal:** Enable continuous monitoring, automated retraining, and deliver the full B2B supplier dashboard.

<br>

### 👤 M1 — Data Engineer

- [ ] Implement **data drift detection** on scan features using Evidently AI
- [ ] Build automated data quality reports: daily HTML summaries emailed to the team
- [ ] Monitor feature store freshness — alert if any feature set is stale (> 24h without update)
- [ ] Set up data archival and retention policy (Azure lifecycle management)
- [ ] Document the full data architecture with flow diagrams (draw.io / Mermaid)

<br>

### 👤 M2 — ML Engineer

- [ ] Implement model performance monitoring: track recommendation click-through rates monthly
- [ ] Set up automated retraining pipelines — triggers when MAPE or NDCG drops below threshold
- [ ] Implement concept drift detection for product trend patterns (seasonal shifts)
- [ ] Build A/B testing framework: compare new recommendation model vs. current champion
- [ ] Document model versioning strategy, retraining schedule, and rollback procedures

<br>

### 👤 M3 — RAG Engineer

- [ ] Monitor RAG quality: track user feedback (thumbs up/down) per persona separately
- [ ] Implement embedding refresh pipeline — weekly update of vector index with new market data
- [ ] Add admin panel for knowledge base management (add/update/delete documents)
- [ ] Measure chatbot business impact: response resolution time, user satisfaction score
- [ ] Fine-tune retrieval for Egyptian market terms and Arabic product names (hybrid search)

<br>

### 👤 M4 — MLOps & Backend

- [ ] Deploy **MLflow** on Azure (managed MLflow via Azure ML)
- [ ] Implement full model lineage: data version → feature version → model version → API version
- [ ] Set up Grafana dashboard: real-time API latency, throughput, error rates, model drift alerts
- [ ] Configure automated retraining pipelines as Azure ML Pipelines with human approval gates
- [ ] Conduct a full security audit: auth flows, API rate limits, data privacy compliance

<br>

### 👤 M5 — Frontend & XAI

Build the **B2B Supplier Web Dashboard** (Streamlit):
- [ ] 🏢 **Retailer Leaderboard** — top-ranked retailers per region with score breakdown
- [ ] 📈 **Demand Forecast View** — predicted demand per category per region + confidence bands
- [ ] 🔍 **SHAP Retailer Explainer** — "Why did we rank this retailer #3?" waterfall chart
- [ ] 🕵️ **Agent Activity Log** — weekly agentic AI report feed with download as PDF
- [ ] 🌍 **Carbon Supply Chain Map** — visualize the carbon footprint of each distribution route

Additional tasks:
- [ ] Role-based access: Consumer (mobile only) / Supplier (web dashboard + mobile) / Admin
- [ ] Push notifications: "Sunflower oil is trending in your area — consider stocking up 🌻"

<br>

---

## 📍 Milestone 5 — Final Documentation & Presentation

> **Goal:** Polish, document, and deliver a world-class demo of both user worlds.

<br>

### 👤 M1 — Data Engineer

- [ ] Write the **Data Engineering Architecture Document** (10+ pages with diagrams)
- [ ] Create data flow diagrams: scan → ETL → feature store → model → recommendation
- [ ] Document all pipelines, schedules, dependencies, and failure handling
- [ ] Prepare a live demo: data pipeline running end-to-end with real product data
- [ ] Write the data engineering section of the final project report

<br>

### 👤 M2 — ML Engineer

- [ ] Write **Model Cards** for all 4 ML models (recommendation, forecast, carbon, supplier scoring)
- [ ] Prepare the Model Development section of the final report with comparison tables
- [ ] Create benchmark: ML recommendations vs. random suggestion vs. human expert picks
- [ ] Demo: scan a product → get carbon score → get restock recommendation — live on phone
- [ ] Propose future improvements: reinforcement learning feedback loop, real-time retraining

<br>

### 👤 M3 — RAG Engineer

- [ ] Write the **RAG Architecture Document** with dual-persona pipeline diagrams
- [ ] Evaluate final chatbot performance against both evaluation datasets (consumer + supplier)
- [ ] Demo: 5 live consumer questions + 5 live supplier questions answered by the chatbot
- [ ] Document prompt engineering strategies for both personas
- [ ] Write the NLP & RAG section of the final project report

<br>

### 👤 M4 — MLOps & Backend

- [ ] Write the **MLOps Runbook**: step-by-step operational guide for the full production system
- [ ] Prepare Cloud Architecture section of the final report with Azure cost estimates
- [ ] Document all CI/CD pipelines, deployment steps, and rollback procedures
- [ ] Create system reliability report: uptime, latency SLAs, incident logs during testing
- [ ] Propose future roadmap: multi-country expansion, Arabic NLP fine-tuning, Oracle ERP native integration

<br>

### 👤 M5 — Frontend & XAI

- [ ] Write the **Executive Summary** — 2-page non-technical business brief
- [ ] Prepare the final **12-minute presentation deck** (max 15 slides, dual-user story)
- [ ] Record a **4-minute demo video**: Consumer flow (scan → recommend) + Supplier flow (forecast → score)
- [ ] Document team retrospective: what worked, what didn't, lessons learned
- [ ] Submit all deliverables and tag the final GitHub release `v2.0.0`

<br>

---

## 📁 Repository Structure

```
ecoscan-pro/
├── mobile/                        # React Native / Expo app
│   ├── src/
│   │   ├── app/                   # Expo Router screens
│   │   │   ├── consumer/          # Consumer-side screens
│   │   │   └── supplier/          # Supplier-side screens
│   │   ├── components/            # Reusable UI components
│   │   ├── services/              # API client, auth, ML service calls
│   │   └── theme/                 # Colors, typography (dark forest aesthetic)
│   └── package.json
│
├── backend/                       # Node.js / Express REST API (Port 4000)
│   ├── src/
│   │   ├── routes/                # Auth, scan, trends, recommendations, B2B
│   │   ├── services/              # AI vision, key rotation, user routing
│   │   └── middleware/            # JWT auth, user-type guard
│   └── package.json
│
├── ml/                            # Python ML services
│   ├── recommendation/            # Product recommendation model (FastAPI)
│   ├── forecasting/               # Demand forecasting model (FastAPI)
│   ├── carbon_scoring/            # Carbon footprint ML model (FastAPI)
│   ├── supplier_scoring/          # Retailer/supplier scoring model (FastAPI)
│   └── rag_pipeline/              # LangChain dual-persona RAG chatbot
│
├── agents/                        # AutoGen / LangGraph agentic pipeline
│   ├── market_watcher.py
│   ├── demand_forecaster.py
│   ├── supplier_scout.py
│   └── eco_report_writer.py
│
├── dashboard/                     # Streamlit B2B supplier dashboard
│
├── data/
│   ├── raw/                       # Raw product, scan, and market data
│   ├── processed/                 # Cleaned & feature-engineered datasets
│   └── knowledge_base/            # RAG document corpus (consumer + supplier)
│
├── mlflow/                        # MLflow tracking configs
├── infra/                         # Azure Bicep / ARM IaC templates
├── tests/                         # Unit + integration tests (extends 18-test suite)
├── notebooks/                     # EDA + experimentation notebooks
├── docs/                          # Architecture diagrams, model cards
├── .github/workflows/             # CI/CD pipelines
├── docker-compose.yml
├── requirements.txt               # Python ML dependencies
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

**2. Start the Backend (Terminal 1)**

```bash
cd backend
npm install
cp .env.example .env
# Fill in: JWT_SECRET, GEMINI_API_KEY, GROQ_API_KEY, DATABASE_URL
npm run seed
npm run dev
```
✅ Backend running at `http://localhost:4000`

**3. Start the ML Services (Terminal 2)**

```bash
cd ml
python -m venv .venv && .venv\Scripts\activate
pip install -r requirements.txt
uvicorn recommendation.main:app --port 8001 &
uvicorn forecasting.main:app --port 8002 &
uvicorn carbon_scoring.main:app --port 8003 &
uvicorn supplier_scoring.main:app --port 8004
```
✅ ML APIs running at `http://localhost:800x`

**4. Start the Mobile App (Terminal 3)**

```bash
cd mobile
npm install
# Update src/services/api.ts with your local IP
npm start
```
Scan QR with **Expo Go** on your phone.

**5. Start the B2B Dashboard (Terminal 4)**

```bash
cd dashboard
pip install streamlit
streamlit run app.py
```
✅ Dashboard at `http://localhost:8501`

<br>

---

## 📊 Expected Business Impact

| Metric | Baseline | EcoScan Pro Target |
|---|---|---|
| Product Restock Decision Time | 1–2 hours (gut feeling) | < 2 minutes (AI recommendation) |
| Demand Forecast Accuracy (MAPE) | No forecasting | < 12% MAPE across categories |
| Carbon Score Coverage | Gemini AI only | 95% coverage via ML + API |
| Supplier Query Resolution | 30–60 min search | < 30 seconds (RAG chatbot) |
| Retailer Scoring | Manual / price-only | 7-KPI ML score with SHAP explanation |
| Consumer Eco-Engagement | Passive scan | Active eco-coins + streaks + challenges |

<br>

---

## 🎨 Design Language

EcoScan Pro keeps the original **dark forest premium aesthetic**:

| Element | Value |
|---|---|
| **Background** | `#0d1f17` — deep forest night green |
| **Accent** | `#e8c46a` — warm gold (coins, CTAs) |
| **Tier A** | `#7fb069` — eco green (low carbon) |
| **Tier B** | `#e8c46a` — amber (medium carbon) |
| **Tier C** | `#d9764a` — terracotta (high carbon) |
| **Typography** | Playfair Display — premium serif |

The B2B supplier dashboard uses the same color palette for brand consistency.

<br>

---

## 🔒 Environment Variables

```env
# backend/.env
PORT=4000
JWT_SECRET=replace_with_long_random_string
GEMINI_API_KEY=AIzaSy...
GROQ_API_KEY=gsk_...
DATABASE_URL=postgresql://...

# ml/.env
AZURE_ML_ENDPOINT=...
OPENAI_API_KEY=sk-...
MLFLOW_TRACKING_URI=...
```

> ⚠️ **Never commit `.env` files.** Copy from `.env.example` and fill in locally.

<br>

---

## 👥 Team Members

| Name | Role | GitHub |
|---|---|---|
| TBD | Data Engineer | — |
| TBD | ML Engineer | — |
| TBD | RAG Engineer | — |
| TBD | MLOps & Backend | — |
| TBD | Frontend & XAI | — |

<br>

---

## 📜 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

<br>

---

<div align="center">

Built with ❤️ as a **Microsoft Machine Learning DEPI Graduation Project**

*EcoScan Pro — Where Sustainability Meets Marketplace Intelligence*

🌱 **Green choices. Smart commerce. Powered by AI.**

</div>

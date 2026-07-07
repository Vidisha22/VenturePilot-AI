# 🚀 VenturePilot AI — Startup Blueprint Generator

<div align="center">

**AI-powered startup advisor that generates a complete, investor-ready Startup Blueprint from a single idea — powered by IBM Granite on IBM watsonx.ai, ChromaDB RAG, and a 7-agent Python architecture.**

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue?style=flat-square&logo=python)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.35%2B-red?style=flat-square&logo=streamlit)](https://streamlit.io)
[![IBM watsonx.ai](https://img.shields.io/badge/IBM-watsonx.ai-0f62fe?style=flat-square&logo=ibm)](https://www.ibm.com/watsonx)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-RAG-green?style=flat-square)](https://www.trychroma.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](LICENSE)

</div>

---

## 📋 Table of Contents

1. [Project Overview](#-project-overview)
2. [Problem Statement](#-problem-statement)
3. [Features](#-features)
4. [Architecture](#-architecture)
5. [Technology Stack](#-technology-stack)
6. [Installation](#-installation)
7. [Configuration](#-configuration)
8. [Usage](#-usage)
9. [Project Structure](#-project-structure)
10. [Startup Score Dashboard](#-startup-score-dashboard)
11. [RAG Knowledge Base](#-rag-knowledge-base)
12. [PDF Report](#-pdf-report)
13. [Deployment](#-deployment)
14. [Future Scope](#-future-scope)
15. [Contributing](#-contributing)
16. [License](#-license)

---

## 🎯 Project Overview

**VenturePilot AI** is an AI-powered Startup Blueprint Generator that transforms a startup idea into a comprehensive, investor-ready business blueprint within minutes. It leverages **IBM Granite** (via IBM watsonx.ai) as the backbone AI model, paired with a **7-agent multi-agent architecture** and **Retrieval-Augmented Generation (RAG)** using ChromaDB to produce structured, context-aware business analysis.

The tool is designed for:
- **First-time entrepreneurs** who need structured business guidance
- **Startup founders** seeking rapid market validation and go-to-market strategy
- **Business students and researchers** exploring AI-driven startup analysis
- **Incubators and accelerators** needing rapid startup assessment tools

---

## 🚩 Problem Statement

Launching a startup requires multi-domain expertise — market research, legal knowledge, financial modelling, marketing strategy, and investor communication. Most first-time founders lack access to this expertise:

- **Expensive consultants** charge ₹50,000–₹5L+ for a business plan
- **Generic templates** don't account for industry, geography, or market timing
- **Fragmented tools** force founders to juggle dozens of different resources
- **Knowledge gaps** around government schemes (Startup India, MSME, DPIIT) leave money on the table

VenturePilot AI solves this by providing **an integrated, AI-driven Blueprint in under 5 minutes, completely free.**

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🤖 **7 AI Agents** | Specialised agents for each business domain, running sequentially |
| 📊 **Market Analysis** | TAM/SAM/SOM sizing, customer personas, and trend analysis |
| 💡 **Business Model Canvas** | Full 9-block BMC with UVP and feasibility scoring |
| ⚔️ **Competitor SWOT** | Competitive landscape, SWOT matrix, and positioning |
| 💰 **Revenue Modelling** | Revenue streams, unit economics, and 3-year projections |
| 🏦 **Funding Advisory** | Startup India, MSME, DPIIT schemes, MUDRA loans |
| 📣 **Marketing Strategy** | GTM plan, digital channels, 90-day launch playbook |
| 🎯 **Investor Pitch** | 12-slide narrative, elevator pitch, Q&A preparation |
| 📈 **Score Dashboard** | Innovation, Market, Scalability, Revenue, Investment, Risk scores |
| 📄 **PDF Report** | Professional PDF with cover, TOC, exec summary, score page |
| 🔍 **RAG Enhancement** | ChromaDB-powered context retrieval from uploaded PDFs |
| 🛡️ **Error Handling** | Graceful recovery from API failures, network errors, empty inputs |
| ⚡ **Live Progress** | Real-time agent status tracking with spinners and status pills |

---

## 🏗️ Architecture

```
┌──────────────────────────────────────────────────────────────────────┐
│                        Streamlit UI (app.py)                          │
│   Hero Banner · Sidebar Form · Live Progress · Score Dashboard        │
│   Blueprint Tabs · PDF Download · Error Handling                      │
└──────────────────────────┬───────────────────────────────────────────┘
                           │ inputs dict
┌──────────────────────────▼───────────────────────────────────────────┐
│                    BlueprintOrchestrator                               │
│         Coordinates 7 agents sequentially with callbacks              │
└──┬──────┬──────┬──────┬──────┬──────┬──────────────────────────────┘
   │      │      │      │      │      │      │
   ▼      ▼      ▼      ▼      ▼      ▼      ▼
 [1]    [2]    [3]    [4]    [5]    [6]    [7]
Idea  Market Compet  Biz  Funding Market  Pitch
Ana   Resrch  itor  Model  Advisor  Strat  Gen

Each Agent follows this pipeline:
┌─────────────────────────────────────────────────────────┐
│  1. _build_prompt(inputs)   → base prompt string         │
│  2. _rag_query(inputs)      → ChromaDB semantic search   │
│  3. build_rag_prompt()      → context-augmented prompt   │
│  4. WatsonxClient.generate()→ IBM Granite text output    │
│  5. Return structured dict  → {output, elapsed, rag_used}│
└─────────────────────────────────────────────────────────┘

RAG Pipeline:
PDF Upload → pdfplumber extract → chunk (1000 chars, 150 overlap)
→ sentence-transformer embed → ChromaDB upsert → persist

At query time:
agent query → embed → ChromaDB similarity search → top-5 chunks
→ prepend to base prompt → IBM Granite
```

### Key Components

| File | Responsibility |
|------|---------------|
| `app.py` | Streamlit UI, session state, CSS injection, score dashboard |
| `config/settings.py` | Environment variable loading and credential validation |
| `core/watsonx_client.py` | IBM Granite client wrapper with retry logic (tenacity) |
| `core/rag_engine.py` | ChromaDB ingestion, embedding, retrieval, prompt augmentation |
| `agents/base_agent.py` | Abstract base with `run()` (RAG + LLM + error handling) |
| `agents/orchestrator.py` | Sequential 7-agent coordinator with progress callbacks |
| `agents/idea_analysis_agent.py` | Business Summary, BMC, UVP, feasibility |
| `agents/market_research_agent.py` | TAM/SAM/SOM, trends, personas |
| `agents/competitor_analysis_agent.py` | Landscape, SWOT, positioning |
| `agents/business_model_agent.py` | Revenue model, unit economics, roadmap |
| `agents/funding_advisor_agent.py` | Startup India, MSME, DPIIT, legal |
| `agents/marketing_strategy_agent.py` | GTM, channels, 90-day plan |
| `agents/pitch_generator_agent.py` | Investor pitch deck, elevator pitch |
| `utils/pdf_generator.py` | ReportLab PDF generation (cover, TOC, exec summary, scores) |
| `utils/helpers.py` | Validation, text utils, startup score computation |

---

## 🛠️ Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **AI / LLM** | IBM Granite (via watsonx.ai) | Text generation for all 7 agent outputs |
| **AI Platform** | IBM watsonx.ai | Hosted model inference with IAM authentication |
| **Vector Store** | ChromaDB | Persistent local vector database for RAG |
| **Embeddings** | sentence-transformers (`all-MiniLM-L6-v2`) | Local PDF chunk embeddings |
| **RAG Framework** | Custom (pdfplumber + ChromaDB) | PDF ingestion, chunking, retrieval |
| **UI Framework** | Streamlit 1.35+ | Interactive web interface |
| **PDF Generation** | ReportLab 4.2+ | Professional PDF report creation |
| **PDF Parsing** | pdfplumber | Text extraction from uploaded PDFs |
| **Retry Logic** | tenacity | Exponential back-off for API calls |
| **Configuration** | python-dotenv | Environment variable management |

---

## 🚀 Installation

### Prerequisites

- **Python 3.10+**
- An active **IBM watsonx.ai** account
- An **IBM Cloud API Key** (IAM)
- A **watsonx.ai Project** with IBM Granite model access
- Internet access (for watsonx.ai API calls and first-run model download)

### 1. Clone the Repository

```bash
git clone https://github.com/your-org/venturepilot-ai.git
cd venturepilot-ai
```

### 2. Create a Virtual Environment

```bash
# Create
python -m venv venv

# Activate — Windows
venv\Scripts\activate

# Activate — macOS / Linux
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

> ⚠️ **First run** downloads the `all-MiniLM-L6-v2` sentence-transformer model (~90 MB). Ensure internet access.

### 4. Configure Credentials

```bash
cp .env.example .env
```

Edit `.env` with your IBM credentials:

```env
IBM_API_KEY=your_ibm_cloud_api_key_here
WATSONX_PROJECT_ID=your_watsonx_project_id_here
WATSONX_URL=https://us-south.ml.cloud.ibm.com
GRANITE_MODEL_ID=meta-llama/llama-3-3-70b-instruct
```

> 🔑 **API Key:** [cloud.ibm.com → Manage → Access (IAM) → API Keys](https://cloud.ibm.com/iam/apikeys)
> 🔑 **Project ID:** watsonx.ai → Your Project → **Manage** tab → **General**

### 5. Run the Application

```bash
streamlit run app.py
```

Opens at **http://localhost:8501**

---

## ⚙️ Configuration Reference

| Variable | Required | Default | Description |
|----------|:--------:|---------|-------------|
| `IBM_API_KEY` | ✅ | — | IBM Cloud IAM API Key |
| `WATSONX_PROJECT_ID` | ✅ | — | watsonx.ai Project ID |
| `WATSONX_URL` | ✅ | `https://us-south.ml.cloud.ibm.com` | Regional service URL |
| `GRANITE_MODEL_ID` | ❌ | `meta-llama/llama-3-3-70b-instruct` | Model identifier |
| `CHROMA_PERSIST_DIR` | ❌ | `./data/chroma_db` | ChromaDB storage path |
| `CHROMA_COLLECTION_NAME` | ❌ | `venturepilot_rag` | Collection name |
| `REPORT_OUTPUT_DIR` | ❌ | `./data/reports` | PDF output directory |
| `UPLOAD_DIR` | ❌ | `./data/uploads` | PDF upload directory |

### IBM watsonx.ai Regions

| Region | URL |
|--------|-----|
| US South (Dallas) | `https://us-south.ml.cloud.ibm.com` |
| EU Germany (Frankfurt) | `https://eu-de.ml.cloud.ibm.com` |
| EU UK (London) | `https://eu-gb.ml.cloud.ibm.com` |
| Japan (Tokyo) | `https://jp-tok.ml.cloud.ibm.com` |
| Australia (Sydney) | `https://au-syd.ml.cloud.ibm.com` |

---

## 📖 Usage

### Generating a Blueprint

1. **Open** the app at `http://localhost:8501`
2. In the **sidebar**, fill in:
   - **Startup Idea** — describe your idea in 2–5 sentences
   - **Industry** — select from 18 categories
   - **Target Audience** — who are your primary customers?
   - **Budget** — initial capital or funding runway
   - **Location / Market** — primary geography
3. *(Optional)* Upload PDFs in the **Knowledge Base** section for RAG enhancement
4. Click **🚀 Generate Startup Blueprint**
5. Watch 7 AI agents analyse your idea in real-time (~2–5 minutes)
6. Explore results in the **Score Dashboard** and **7 section tabs**
7. Click **📥 Download PDF Report** for the full formatted report

### Uploading Knowledge Base PDFs

Upload startup-related PDFs in the sidebar to enrich AI responses:
- Startup India / DPIIT scheme guides
- MSME registration documents
- Industry-specific market reports
- Government grant application guides
- Your own research or business plan drafts

### Understanding the Score Dashboard

After generation, VenturePilot AI scores your startup across 6 dimensions:

| Score | What it Measures |
|-------|-----------------|
| Innovation Score | Uniqueness, AI/tech differentiation, novelty indicators |
| Market Potential | Market size signals (TAM/SAM/SOM), growth trends |
| Scalability | Platform potential, automation, global expansion signals |
| Revenue Model | Revenue stream clarity, unit economics, monetisation |
| Investment Readiness | Funding pathway clarity, investor-facing metrics |
| Risk Level | Risk/challenge density (inverted — higher = lower risk) |

---

## 📁 Project Structure

```
VenturePilot AI/
├── app.py                             # Main Streamlit application
├── requirements.txt                   # Python dependencies
├── .env.example                       # Environment variable template
├── README.md                          # This file
│
├── .streamlit/
│   └── config.toml                    # Streamlit theme & server config
│
├── config/
│   ├── __init__.py
│   └── settings.py                    # Centralised configuration loader
│
├── core/
│   ├── __init__.py
│   ├── watsonx_client.py              # IBM Granite client (singleton + retry)
│   └── rag_engine.py                  # ChromaDB RAG pipeline (ingest + retrieve)
│
├── agents/
│   ├── __init__.py
│   ├── base_agent.py                  # Abstract base: run() + RAG + error handling
│   ├── idea_analysis_agent.py         # Agent 1: Business Summary, BMC, UVP
│   ├── market_research_agent.py       # Agent 2: TAM/SAM/SOM, trends, personas
│   ├── competitor_analysis_agent.py   # Agent 3: Landscape, SWOT, positioning
│   ├── business_model_agent.py        # Agent 4: Revenue model, economics
│   ├── funding_advisor_agent.py       # Agent 5: Startup India, MSME, legal
│   ├── marketing_strategy_agent.py    # Agent 6: GTM, channels, 90-day plan
│   ├── pitch_generator_agent.py       # Agent 7: Investor pitch deck
│   └── orchestrator.py               # Multi-agent coordinator + StartupBlueprint
│
├── utils/
│   ├── __init__.py
│   ├── pdf_generator.py               # ReportLab PDF (cover, TOC, exec, scores)
│   └── helpers.py                     # Validation, text utils, score computation
│
└── data/
    ├── chroma_db/                     # ChromaDB vector store (auto-created)
    ├── uploads/                       # Uploaded PDFs (auto-created)
    └── reports/                       # Generated PDF reports (auto-created)
```

---

## 📈 Startup Score Dashboard

VenturePilot AI computes heuristic startup scores from the generated blueprint content:

```
Score Computation Algorithm:
─────────────────────────────────────────────────────────
1. Aggregate all section text → lowercase corpus
2. For each dimension: count keyword hits, normalise to 0–100
3. Apply industry-based bonuses (AI/Tech startups → +Innovation)
4. Risk score is inverted (fewer risk mentions = higher score)
5. Section richness bonus: +1 per fully-generated section (max +10)
6. Overall = weighted average of all 6 dimensions + richness bonus

Weights:
  Innovation  20%
  Market      20%
  Scalability 15%
  Revenue     15%
  Investment  15%
  Risk        15%
  Richness    +bonus
─────────────────────────────────────────────────────────
```

> **Note:** Scores are indicative only. They reflect blueprint content richness and keyword density, not real-world due diligence.

---

## 🗄️ RAG Knowledge Base

VenturePilot AI uses Retrieval-Augmented Generation (RAG) to enhance AI responses with relevant context from uploaded PDF documents.

**How it works:**

```
PDF Upload  →  pdfplumber text extraction
           →  Character-level chunking (1,000 chars, 150 overlap)
           →  all-MiniLM-L6-v2 embedding (local)
           →  ChromaDB upsert (persistent on disk)

At generation time (per agent):
  agent._rag_query(inputs)  →  embed query
  →  ChromaDB similarity search (cosine, top-5 chunks)
  →  Filter by distance < 0.85
  →  Prepend context block to base prompt
  →  Send augmented prompt to IBM Granite
```

**Recommended PDFs to upload:**
- Startup India DPIIT recognition guide
- MSME registration and scheme documents
- Industry-specific market reports
- MUDRA loan application guides
- Government grant eligibility documents
- Your own business plan or research

---

## 📄 PDF Report Structure

The generated PDF report contains:

| Page | Content |
|------|---------|
| **Cover Page** | Startup name, metadata, generation timestamp, branding |
| **Table of Contents** | Numbered list of all sections |
| **Executive Summary** | Startup overview table, section list, generation stats |
| **Section 1–7** | Full AI-generated content for each agent |
| **Score Dashboard** | Visual score bars for all 6 dimensions + overall grade |
| **Statistics** | Per-agent timing, RAG usage, word counts |
| **Disclaimer** | AI-generated content disclaimer |

---

## 🚀 Deployment

### Streamlit Community Cloud

1. Push to a **public GitHub repository**
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your repo, set `app.py` as entry point
4. Add secrets in **Settings → Secrets** (TOML format):

```toml
IBM_API_KEY = "your_ibm_api_key"
WATSONX_PROJECT_ID = "your_project_id"
WATSONX_URL = "https://us-south.ml.cloud.ibm.com"
GRANITE_MODEL_ID = "meta-llama/llama-3-3-70b-instruct"
```

### Docker

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8501
HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health || exit 1

CMD ["streamlit", "run", "app.py", \
     "--server.port=8501", \
     "--server.address=0.0.0.0", \
     "--server.headless=true"]
```

```bash
docker build -t venturepilot-ai .
docker run -p 8501:8501 --env-file .env venturepilot-ai
```

---

## 🔮 Future Scope

| Enhancement | Priority | Description |
|------------|----------|-------------|
| **Parallel Agent Execution** | High | Run independent agents concurrently (asyncio) |
| **Multilingual Support** | High | Generate blueprints in Hindi, Spanish, Mandarin |
| **Industry-Specific Agents** | Medium | Specialised sub-agents for FinTech, HealthTech |
| **Competitor Web Search** | Medium | Real-time web search integration for live competitor data |
| **Financial Projections** | Medium | Auto-generate Excel/CSV financial models |
| **Pitch Deck Export** | Medium | PPTX slide deck export using python-pptx |
| **Interactive Editing** | Low | Allow users to edit and regenerate individual sections |
| **Startup Database** | Low | Store and compare multiple blueprints |
| **API Endpoint** | Low | REST API for programmatic blueprint generation |
| **Multi-Model Support** | Low | Support for other IBM Granite variants and model sizes |

---

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Follow the existing code style (PEP 8, type hints, docstrings)
4. Test your changes: `streamlit run app.py`
5. Commit: `git commit -m "feat: add my feature"`
6. Push and open a Pull Request

### Code Guidelines
- All functions must have docstrings
- Use type hints throughout
- Preserve the multi-agent architecture
- Do not remove IBM Granite or ChromaDB integration
- Test with and without PDF uploads (RAG on/off)

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

## 🙏 Acknowledgements

| Tool / Service | Purpose |
|---------------|---------|
| **IBM watsonx.ai** | Foundation model hosting and inference platform |
| **IBM Granite** | Large language model for all blueprint generation |
| **ChromaDB** | Persistent local vector database for RAG |
| **Streamlit** | Rapid, beautiful Python web UI framework |
| **ReportLab** | Professional PDF report generation |
| **sentence-transformers** | Local embedding model for RAG |
| **pdfplumber** | PDF text extraction for knowledge base |
| **tenacity** | Retry logic for API resilience |

---

<div align="center">
  <strong>Built with ❤️ using IBM Granite · watsonx.ai · ChromaDB · Streamlit · ReportLab</strong><br/>
  <sub>VenturePilot AI — Turning startup ideas into investor-ready blueprints</sub>
</div>

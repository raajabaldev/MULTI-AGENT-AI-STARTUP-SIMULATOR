# VentureBoard — Multi-Agent AI Startup Simulator

VentureBoard is a startup feasibility and business intelligence platform designed to evaluate business ideas through structured business discovery, deterministic economic and financial analysis, scenario simulation and multi-dimensional feasibility assessment.

The project aims to evolve into an AI-powered decision-support platform combining Retrieval-Augmented Generation (RAG), machine learning and a coordinated multi-agent AI boardroom.

The current implementation establishes the frontend, backend APIs, database models and core analytical engines. Advanced AI integrations are part of the planned development roadmap.

## Key Features

### Implemented Functionality

- **Startup Discovery:** Create and manage startup evaluation workspaces.
- **Business Classification:** Rule-based classification of business ideas across customer relationships, operating models, revenue models, distribution channels and fulfilment models.
- **Adaptive Questionnaire:** Collect structured startup information through quick and detailed assessment modes.
- **Economic Analysis:** Calculate production, cost, demand, contribution margin and break-even indicators.
- **Financial Analysis:** Evaluate revenue, expenses, profitability, CAC, LTV, cash flow, burn rate, runway, ROI, NPV and IRR.
- **Scenario Simulation:** Recalculate financial outcomes under alternative business assumptions.
- **Feasibility Assessment:** Evaluate market, financial, technical, operational, competitive and risk dimensions.
- **Dashboard:** Present startup evaluation metrics and analytical visualisations.

### Planned Advanced Capabilities

- LLM-powered specialist agents.
- LangGraph-based multi-agent orchestration.
- Retrieval-Augmented Generation (RAG).
- Vector-based knowledge retrieval and source-grounded market research.
- Machine learning-based forecasting and startup prediction.
- AI-powered boardroom discussions.
- Comprehensive automated feasibility reports.

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | Next.js, React, TypeScript, Tailwind CSS |
| Visualisation | Recharts |
| Backend | Python, FastAPI |
| ORM | SQLAlchemy |
| Data Validation | Pydantic |
| Database | SQLite (current default configuration) |
| Testing | Pytest, FastAPI TestClient |
| Version Control | Git, GitHub |

### Planned Technologies

LangGraph, LLM APIs, embedding models, vector databases, PostgreSQL, Scikit-learn and XGBoost are intended for subsequent development and are not represented as fully integrated components of the current implementation.

## Project Structure

```text
VentureBoard/
├── frontend/
│   ├── src/
│   │   ├── app/                  # Application routes and pages
│   │   ├── components/           # Reusable UI components
│   │   ├── contexts/             # Shared application state
│   │   └── lib/                  # API utilities and helpers
│   └── package.json
│
├── backend/
│   ├── app/
│   │   ├── api/                  # REST API routes
│   │   ├── ai_agents/             # Classification and questionnaire logic
│   │   ├── core/                 # Configuration and model inputs
│   │   ├── database/             # SQLAlchemy models and sessions
│   │   ├── economics/            # Economic calculation engine
│   │   ├── financial_analysis/   # Financial calculation engine
│   │   ├── reports/              # Feasibility assessment
│   │   ├── schemas/              # Request and response schemas
│   │   └── main.py               # FastAPI application entry point
│   │
│   ├── tests/                    # Backend tests
│   └── requirements.txt
│
└── docs/                         # Project documentation
```

## Getting Started

### Prerequisites

- Node.js and npm
- Python 3.10 or compatible version
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/raajabaldev/MULTI-AGENT-AI-STARTUP-SIMULATOR.git

cd MULTI-AGENT-AI-STARTUP-SIMULATOR
```

### 2. Start the Backend

```bash
cd backend

python -m venv venv
```

Activate the virtual environment:

**Windows**
```bash
venv\Scripts\activate
```

**Linux / macOS**
```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the FastAPI development server:

```bash
uvicorn app.main:app --reload
```

The backend will be available at:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

### 3. Start the Frontend

Open a separate terminal:

```bash
cd frontend

npm install

npm run dev
```

Open the application at:

```text
http://localhost:3000
```

Ensure the frontend API configuration points to the running backend.

## Testing

The backend uses Pytest and FastAPI TestClient.

Run the test suite from the backend directory:

```bash
pytest -v
```

## Development Status

| Component | Status |
|---|---|
| Frontend application foundation | Implemented |
| Dashboard and application navigation | Implemented |
| Startup discovery and classification | Implemented |
| Adaptive questionnaire | Implemented |
| Backend REST API | Implemented |
| Relational database models | Implemented |
| Economic calculation engine | Implemented |
| Financial analysis engine | Implemented |
| Feasibility assessment engine | Implemented |
| Scenario simulation endpoint | Implemented |
| LLM integrations | Planned |
| RAG and vector database | Planned |
| Multi-agent orchestration | Planned |
| ML prediction models | Planned |
| AI-generated boardroom discussions | Planned |

*Implementation status refers to the current repository snapshot and does not imply production readiness.*

## Project Objective

The long-term objective is to develop an integrated startup decision-support environment in which specialised AI agents evaluate a proposed venture from strategic, marketing, financial, technical, operational and risk perspectives.

By combining deterministic calculations with evidence-grounded AI reasoning, VentureBoard aims to provide structured, transparent and explainable startup feasibility assessments.

## Repository

[GitHub — Multi-Agent AI Startup Simulator](https://github.com/raajabaldev/MULTI-AGENT-AI-STARTUP-SIMULATOR)

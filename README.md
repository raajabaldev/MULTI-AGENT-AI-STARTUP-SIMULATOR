# VentureBoard — Multi-Agent AI Startup Simulator

VentureBoard is an AI-powered startup feasibility and business intelligence platform that evaluates business ideas using deterministic economic and financial engines, market research (RAG), machine learning models, and an orchestrated multi-agent AI boardroom.

## Project Structure

```text
VentureBoard/
├── frontend/                   # Next.js (App Router), React, TypeScript, Tailwind CSS, shadcn/ui, Recharts
├── backend/                    # Independent Python / FastAPI backend (implemented in subsequent phases)
│   ├── app/
│   │   ├── api/                # REST API endpoints
│   │   ├── core/               # Configuration, security, settings
│   │   ├── database/           # PostgreSQL & pgvector models and migrations
│   │   ├── ai_agents/          # LangGraph 6-agent AI Boardroom & adaptive questionnaire
│   │   ├── rag/                # Vector search, citations, external research pipeline
│   │   ├── economics/          # Deterministic microeconomics & cost/production engines
│   │   ├── financial_analysis/ # Deterministic NPV, IRR, ROI, break-even, CAC/LTV, cash flow
│   │   ├── ml_models/          # Pandas, NumPy, Scikit-learn, XGBoost forecasting
│   │   └── reports/            # Explainable feasibility scoring & report generation
│   └── tests/                  # Pytest unit and integration suites
└── docs/                       # Architecture & phased development documentation
```

## Current Phase

- **Phase 1 (Active):** Frontend foundation, persistent enterprise shell, design system, and Overview Dashboard using clearly labelled illustrative sample data (`src/data/mock/`).
- No external AI APIs or database connections are wired in Phase 1.

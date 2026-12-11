# VentureBoard Incremental Development Plan

## Phase 1 — Frontend Foundation & Overview Dashboard (Current)
- Clean separation of `frontend/`, `backend/` submodules, and `docs/`.
- Persistent dark-navy sidebar (`#172B4D`) + light-grey canvas (`#F3F6F8`) + white card workspace (`#FFFFFF`) + primary blue (`#0A66C2`).
- Top navigation bar (global search, notifications, active startup workspace switcher, user profile menu).
- Main Overview Dashboard with clearly labelled **Sample Data** banner and provenance indicators:
  - 4 primary KPI cards (Overall Feasibility Score, Estimated Market Opportunity, Projected Annual Revenue, Initial Capital Requirement).
  - Revenue vs Expenses chart and Cost Distribution doughnut chart.
  - Business Intelligence grid (Market Growth, Feasibility Breakdown, Risk Distribution, Cash Flow Projections, Customer Acquisition Trends, Break-Even Analysis).
  - Business Insights (Major Opportunities, Major Threats, Financial Warnings, Missing Information, Recommended Actions, Recent Startup Evaluations).
- Reachable route stubs for all navigation modules.

## Phase 2 — Backend Core & PostgreSQL/pgvector Foundation
- FastAPI application factory, health checks, environment config, SQLAlchemy + Alembic + pgvector setup.

## Phase 3 — Startup Intake & Adaptive Questionnaire
- Multi-step startup evaluation form, B2B/B2C/B2B2C/C2C and business-model classification, missing-variable detection, adaptive follow-up questions.

## Phase 4 — Deterministic Economics & Financial Analysis Engines
- Pure Python modules for TP/AP/MP, FC/VC/TC/AFC/AVC/AC/MC/SAC/LAC, demand/supply elasticity, equilibrium, NPV, IRR, ROI, break-even, CAC, LTV, burn rate, runway, and interactive assumption recalculation.

## Phase 5 — Market Intelligence & RAG Research Pipeline
- TAM/SAM/SOM modeling, competitor benchmarking, source citations, research dates, and explicit distinction between verified facts and assumptions.

## Phase 6 — Multi-Agent AI Boardroom (LangGraph) & Entrepreneur Advisor
- Orchestrated workflow across CEO, Marketing Manager, Financial Analyst, Technical Architect, Risk Analyst, Investor, and Entrepreneur Advisor.

## Phase 7 — Scenario Simulator, ML Forecasting & Reports
- Base/Optimistic/Pessimistic what-if simulator, Scikit-learn/XGBoost predictions, SWOT, risk heatmap, and downloadable feasibility reports.

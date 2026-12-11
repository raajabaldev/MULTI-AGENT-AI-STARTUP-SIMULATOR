"""Unit & API integration tests for VentureBoard deterministic engines."""

from __future__ import annotations

import os
from pathlib import Path
import sys
from fastapi.testclient import TestClient

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

# Use isolated test SQLite database
TEST_DB = BACKEND_DIR / "test_ventureboard.db"
if TEST_DB.exists():
    TEST_DB.unlink()
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB.as_posix()}"

from app.main import app  # noqa: E402
from app.database.session import init_db  # noqa: E402


init_db()
client = TestClient(app)


def test_empty_state_starts_with_zero_startups() -> None:
    resp = client.get("/api/v1/startups")
    assert resp.status_code == 200
    data = resp.json()
    assert data["count"] == 0
    assert data["items"] == []


def test_saas_submission_questionnaire_and_deterministic_calculations() -> None:
    # 1. Create a real SaaS startup in INR
    create_resp = client.post(
        "/api/v1/startups",
        json={
            "startup_name": "RupeeFlow Billing",
            "business_idea": "Automated GST invoicing SaaS for SMEs in Bengaluru.",
            "industry": "FinTech SaaS",
            "country": "India",
            "state_region": "Karnataka",
            "target_city_market": "Bengaluru",
            "offering_type": "Product",
            "target_customer_segment": "Small retail & B2B merchants",
            "business_type": "B2B",
            "business_model": "SaaS",
            "available_capital_inr": 1000000,
            "launch_timeline": "3-6 months",
        },
    )
    assert create_resp.status_code == 201
    bundle = create_resp.json()
    startup_id = bundle["startup"]["id"]

    # Before questionnaire is filled, overall feasibility must report Insufficient information
    assert bundle["feasibility"]["overall_score"] is None
    assert bundle["feasibility"]["overall_status"] == "Insufficient information"

    # 2. Fetch adaptive questionnaire & verify SaaS-specific + conditional question
    q_resp = client.get(f"/api/v1/startups/{startup_id}/questionnaire")
    assert q_resp.status_code == 200
    q_ids = {q["id"] for q in q_resp.json()["questions"]}
    assert "subscription_price_inr" in q_ids
    assert "machinery_investment_inr" not in q_ids  # Manufacturing-only excluded
    assert "employee_count" not in q_ids  # Conditional on has_hired_team=True

    # 3. Save answers
    save_resp = client.put(
        f"/api/v1/startups/{startup_id}/questionnaire",
        json={
            "mark_completed": True,
            "answers": {
                "subscription_price_inr": {"value": 2000, "is_unknown": False},
                "expected_customers": {"value": 100, "is_unknown": False},
                "monthly_new_customers": {"value": 20, "is_unknown": False},
                "monthly_churn_pct": {"value": 5, "is_unknown": False},
                "development_cost_upfront_inr": {"value": 300000, "is_unknown": False},
                "hosting_cost_monthly_inr": {"value": 20000, "is_unknown": False},
                "monthly_marketing_budget_inr": {"value": 40000, "is_unknown": False},
                "monthly_operating_expenses_inr": {"value": 60000, "is_unknown": False},
                "has_hired_team": {"value": True, "is_unknown": False},
                "employee_count": {"value": 2, "is_unknown": False},
                "estimated_tam_inr": {"value": 250000000, "is_unknown": False},
                "competitor_count": {"value": 4, "is_unknown": False},
                "differentiation_strength": {"value": "4", "is_unknown": False},
                "founder_domain_experience_years": {"value": 5, "is_unknown": False},
                "technical_readiness": {"value": "4", "is_unknown": False},
                "regulatory_complexity": {"value": "2", "is_unknown": False},
            },
        },
    )
    assert save_resp.status_code == 200
    evaluated = save_resp.json()

    # Exact deterministic math checks:
    # Price = 2000, Customers = 100 -> Monthly Revenue / MRR = 2,00,000, ARR = 24,00,000
    fin = evaluated["financials"]["summary"]
    assert fin["monthly_revenue_inr"] == 200000
    assert fin["annual_revenue_inr"] == 2400000
    assert fin["mrr_inr"] == 200000
    assert fin["arr_inr"] == 2400000
    # Hosting 20,000 / 100 = 200 variable cost per customer -> CM = 2000 - 200 = 1800
    econ = evaluated["economics"]["summary"]
    assert econ["variable_cost_per_unit_inr"] == 200.0
    assert econ["contribution_margin_inr"] == 1800.0
    # Fixed cost = 60,000 + 40,000 = 100,000 -> BEP Qty = 100,000 / 1800 = 55.6
    assert econ["fixed_cost_monthly_inr"] == 100000.0
    assert round(econ["break_even_quantity"], 1) == 55.6
    # CAC = 40,000 / 20 = 2,000; LTV = 1800 * (100 / 5) = 36,000; LTV:CAC = 18.0
    assert fin["cac_inr"] == 2000
    assert fin["ltv_inr"] == 36000
    assert fin["ltv_cac_ratio"] == 18.0
    # Production metrics must be Not Applicable for SaaS
    assert evaluated["economics"]["production_relevant"] is False

    # Feasibility score must now be evaluated cleanly
    feas = evaluated["feasibility"]
    assert feas["overall_status"] == "evaluated"
    assert feas["overall_score"] is not None
    assert 0 <= feas["overall_score"] <= 100

    # 4. Scenario simulation endpoint
    sim_resp = client.post(
        f"/api/v1/startups/{startup_id}/simulate",
        json={"selling_price_multiplier": 1.2, "volume_multiplier": 1.0},
    )
    assert sim_resp.status_code == 200
    assert sim_resp.json()["scenarios"]["custom"]["summary"]["monthly_revenue_inr"] == 240000


def test_manufacturing_production_metrics_and_unknown_handling() -> None:
    create_resp = client.post(
        "/api/v1/startups",
        json={
            "startup_name": "EcoBox Packaging",
            "business_idea": "Biodegradable corrugated boxes for D2C brands.",
            "industry": "Manufacturing",
            "country": "India",
            "state_region": "Gujarat",
            "target_city_market": "Ahmedabad",
            "offering_type": "Product",
            "target_customer_segment": "D2C e-commerce brands",
            "business_type": "B2B",
            "business_model": "Manufacturing",
            "available_capital_inr": 2500000,
            "launch_timeline": "6-12 months",
        },
    )
    assert create_resp.status_code == 201
    sid = create_resp.json()["startup"]["id"]

    # Mark some fields unknown -> should NOT fabricate LTV or fail
    save_resp = client.put(
        f"/api/v1/startups/{sid}/questionnaire",
        json={
            "answers": {
                "selling_price_per_unit_inr": {"value": 100, "is_unknown": False},
                "expected_monthly_production": {"value": 5000, "is_unknown": False},
                "production_capacity": {"value": 8000, "is_unknown": False},
                "machinery_investment_inr": {"value": 1200000, "is_unknown": False},
                "raw_material_cost_per_unit_inr": {"value": 45, "is_unknown": False},
                "distribution_cost_per_unit_inr": {"value": 10, "is_unknown": False},
                "labour_cost_monthly_inr": {"value": 90000, "is_unknown": False},
                "workers_count": {"value": 6, "is_unknown": False},
                "monthly_operating_expenses_inr": {"value": 60000, "is_unknown": False},
                "monthly_marketing_budget_inr": {"value": None, "is_unknown": True},
            }
        },
    )
    assert save_resp.status_code == 200
    data = save_resp.json()
    assert data["economics"]["production_relevant"] is True
    assert len(data["economics"]["charts"]["production_schedule"]) > 0
    assert data["financials"]["summary"]["cac_inr"] is None
    assert any("unknown" in m.lower() for m in data["financials"]["missing_inputs"])

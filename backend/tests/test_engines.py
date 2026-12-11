"""Mandatory Phase 1 tests: 5-D classification, discovery interview, indicators, and math."""

from __future__ import annotations

import os
from pathlib import Path
import sys
from fastapi.testclient import TestClient

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

TEST_DB = BACKEND_DIR / "test_ventureboard.db"
if TEST_DB.exists():
    TEST_DB.unlink()
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB.as_posix()}"

from app.ai_agents.classification import classify_business_idea  # noqa: E402
from app.database.session import init_db  # noqa: E402
from app.main import app  # noqa: E402


init_db()
client = TestClient(app)


def test_empty_state_starts_with_zero_startups() -> None:
    resp = client.get("/api/v1/startups")
    assert resp.status_code == 200
    data = resp.json()
    assert data["count"] == 0
    assert data["items"] == []


def test_seven_mandatory_business_classifications() -> None:
    # 1. Cosmetics D2C brand -> B2C + D2C, NEVER C2C
    cosmetics = classify_business_idea(
        "An organic D2C skincare cosmetics brand selling Vitamin C serums directly to consumers through our own website and Instagram, manufactured via a contract lab."
    )
    assert "B2C" in cosmetics["customer_relationships"]
    assert "D2C" in cosmetics["customer_relationships"]
    assert "C2C" not in cosmetics["customer_relationships"]
    assert "D2C Brand" in cosmetics["operating_models"]
    assert "One-Time Product Sale" in cosmetics["revenue_models"]
    assert "Own Website" in cosmetics["distribution_channels"]
    assert any(
        m in cosmetics["sourcing_fulfilment_models"]
        for m in ("Contract Manufacturing", "Private Label")
    )

    # 2. B2B SaaS inventory management platform
    saas = classify_business_idea(
        "A cloud B2B SaaS inventory management and GST billing software for wholesale distributors and SMEs."
    )
    assert saas["customer_relationships"] == ["B2B"]
    assert "SaaS" in saas["operating_models"]
    assert "Monthly Subscription" in saas["revenue_models"]

    # 3. Food delivery marketplace
    food = classify_business_idea(
        "A hyperlocal food delivery marketplace connecting local restaurants with hungry diners via a mobile app charging commission on orders."
    )
    assert "B2B" in food["customer_relationships"]
    assert "B2C" in food["customer_relationships"]
    assert "Marketplace" in food["operating_models"]
    assert "Marketplace Commission" in food["revenue_models"]

    # 4. Manufacturing business
    mfg = classify_business_idea(
        "A factory manufacturing biodegradable corrugated packaging boxes for industrial and e-commerce companies."
    )
    assert "Manufacturing" in mfg["operating_models"]
    assert "B2B" in mfg["customer_relationships"]
    assert "One-Time Product Sale" in mfg["revenue_models"]

    # 5. Freelance services marketplace
    freelance = classify_business_idea(
        "A freelance services marketplace helping SMEs hire vetted designers and developers with a platform commission."
    )
    assert "Marketplace" in freelance["operating_models"]
    assert any(
        r in freelance["revenue_models"]
        for r in ("Commission-Based Revenue", "Transaction Fee")
    )

    # 6. Education subscription platform
    edtech = classify_business_idea(
        "An online education and test prep subscription platform offering monthly memberships and individual video courses for students."
    )
    assert "Education and Training" in edtech["operating_models"]
    assert "Subscription Service" in edtech["operating_models"]
    assert "Monthly Subscription" in edtech["revenue_models"]
    assert "One-Time Product Sale" in edtech["revenue_models"]

    # 7. Hybrid business model (Hardware + Software)
    hybrid = classify_business_idea(
        "A hybrid business selling smart IoT cold-chain hardware sensors plus a recurring cloud SaaS monitoring subscription for pharma warehouses."
    )
    assert "SaaS" in hybrid["operating_models"]
    assert "Hardware + Software" in hybrid["operating_models"]
    assert "Hybrid" in hybrid["operating_models"]


def test_discovery_flow_d2c_cosmetics_and_independent_indicators() -> None:
    create_resp = client.post(
        "/api/v1/startups",
        json={
            "startup_name": "GlowRoots Botanicals",
            "business_idea": "A D2C skincare cosmetics brand selling botanical face serums directly to consumers via our own website and Instagram using third-party contract manufacturing.",
            "target_city_market": "Pan-India",
            "startup_stage": "Idea Stage",
            "assessment_mode": "quick",
            "budget_status": "known",
            "available_capital_inr": 600000,
        },
    )
    assert create_resp.status_code == 201
    bundle = create_resp.json()
    sid = bundle["startup"]["id"]

    # Verify D2C classification persisted & 0% completeness initially
    assert "D2C" in bundle["classification"]["customer_relationships"]
    assert "C2C" not in bundle["classification"]["customer_relationships"]
    assert bundle["questionnaire_summary"]["information_completeness_pct"] == 0.0
    assert bundle["feasibility"]["overall_status"] == "Insufficient information"

    # Fetch Quick Discovery questions (~5 high-impact questions for D2C)
    q_resp = client.get(f"/api/v1/startups/{sid}/questionnaire")
    assert q_resp.status_code == 200
    qs = q_resp.json()["questions"]
    assert len(qs) == 5
    assert qs[0]["id"] == "sourcing_approach"  # Prioritized first for D2C cosmetics!

    # Answer 2 with USER-PROVIDED (including natural-language '₹1,200'), 1 UNKNOWN, 1 untouched
    save_resp = client.put(
        f"/api/v1/startups/{sid}/questionnaire",
        json={
            "answers": {
                "sourcing_approach": {
                    "value": "Third-Party / Contract Manufacturing",
                    "is_unknown": False,
                },
                "selling_price_per_unit_inr": {
                    "value": None,
                    "answer_text": "around ₹1,200",
                    "is_unknown": False,
                },
                "variable_cost_per_unit_inr": {
                    "value": None,
                    "is_unknown": True,
                },
            }
        },
    )
    assert save_resp.status_code == 200
    saved = save_resp.json()
    # Natural-language parser extracted 1200; 2 out of 5 confirmed user answers = 40.0%
    assert saved["startup"]["questionnaire_answers"]["selling_price_per_unit_inr"]["value"] == 1200.0
    assert saved["questionnaire_summary"]["answered_count"] == 2
    assert saved["questionnaire_summary"]["unknown_count"] == 1
    assert saved["questionnaire_summary"]["information_completeness_pct"] == 40.0

    # Trigger 'Research this for me' on missing gaps -> sets AI-ESTIMATED without inflating USER completeness!
    res_resp = client.post(
        f"/api/v1/startups/{sid}/questionnaire/research",
        json={},
    )
    assert res_resp.status_code == 200
    researched = res_resp.json()
    assert researched["questionnaire_summary"]["information_completeness_pct"] == 40.0  # Unchanged!
    assert researched["questionnaire_summary"]["research_coverage_pct"] == 100.0
    assert researched["questionnaire_summary"]["estimated_count"] == 3
    assert researched["financials"]["summary"]["annual_revenue_inr"] is not None


def test_saas_deterministic_math_and_versioning() -> None:
    create_resp = client.post(
        "/api/v1/startups",
        json={
            "startup_name": "RupeeFlow Billing",
            "business_idea": "Automated GST invoicing B2B SaaS for SMEs in Bengaluru.",
            "target_city_market": "Bengaluru",
            "startup_stage": "Pre-Revenue",
            "assessment_mode": "detailed",
            "budget_status": "known",
            "available_capital_inr": 1000000,
        },
    )
    assert create_resp.status_code == 201
    sid = create_resp.json()["startup"]["id"]

    save_resp = client.put(
        f"/api/v1/startups/{sid}/questionnaire",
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
    fin = evaluated["financials"]["summary"]
    econ = evaluated["economics"]["summary"]

    assert fin["monthly_revenue_inr"] == 200000
    assert fin["annual_revenue_inr"] == 2400000
    assert econ["contribution_margin_inr"] == 1800.0
    assert round(econ["break_even_quantity"], 1) == 55.6
    assert fin["cac_inr"] == 2000
    assert fin["ltv_inr"] == 36000
    assert fin["ltv_cac_ratio"] == 18.0
    assert evaluated["startup"]["current_version"] == 2
    assert len(evaluated["versions"]) >= 2

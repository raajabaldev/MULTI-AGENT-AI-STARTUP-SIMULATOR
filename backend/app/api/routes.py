"""FastAPI REST endpoints for VentureBoard evaluations, engines, and reports."""

from __future__ import annotations

from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai_agents.questionnaire import (
    BUSINESS_MODELS,
    BUSINESS_TYPES,
    get_adaptive_questions,
    suggest_classification,
    validate_and_summarize_answers,
)
from app.core.model_inputs import extract_normalized_inputs
from app.database.models import AssumptionOverride, ScoringConfiguration, StartupEvaluation
from app.database.session import get_db
from app.economics.engine import compute_economics_analysis
from app.financial_analysis.engine import compute_financial_analysis
from app.reports.feasibility import DEFAULT_SCORING_WEIGHTS, compute_feasibility_assessment
from app.schemas.startup import (
    ClassificationSuggestionRequest,
    FinancialOverridesRequest,
    QuestionnaireSaveRequest,
    ScenarioSimulateRequest,
    ScoringConfigUpdate,
    StartupCreate,
    StartupOut,
    StartupUpdate,
)

router = APIRouter()


def _get_or_404(db: Session, startup_id: str) -> StartupEvaluation:
    row = db.get(StartupEvaluation, startup_id)
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Startup evaluation not found.")
    return row


def _get_scoring_config(db: Session) -> ScoringConfiguration:
    cfg = db.get(ScoringConfiguration, "default")
    if not cfg:
        cfg = ScoringConfiguration(
            id="default",
            weights=dict(DEFAULT_SCORING_WEIGHTS),
            display_currency="INR",
        )
        db.add(cfg)
        db.commit()
        db.refresh(cfg)
    return cfg


def _build_full_evaluation_bundle(
    db: Session,
    startup: StartupEvaluation,
    overrides: dict[str, Any] | None = None,
    growth_rate_monthly_pct: float = 4.0,
) -> dict[str, Any]:
    cfg = _get_scoring_config(db)
    stored_override = db.scalars(
        select(AssumptionOverride).where(AssumptionOverride.startup_id == startup.id)
    ).first()
    merged_overrides = dict(stored_override.overrides if stored_override else {})
    if overrides:
        merged_overrides.update(overrides)

    inputs = extract_normalized_inputs(startup, overrides=merged_overrides)
    economics = compute_economics_analysis(inputs)
    financials = compute_financial_analysis(inputs, growth_rate_monthly_pct=growth_rate_monthly_pct)
    feasibility = compute_feasibility_assessment(
        startup=startup,
        inputs=inputs,
        economics=economics,
        financials=financials,
        weights=cfg.weights,
    )
    questionnaire_summary = validate_and_summarize_answers(
        startup.business_model, startup.questionnaire_answers or {}
    )

    return {
        "startup": StartupOut.model_validate(startup).model_dump(mode="json"),
        "questionnaire_summary": questionnaire_summary,
        "economics": economics,
        "financials": financials,
        "feasibility": feasibility,
        "scoring_weights": cfg.weights,
        "display_currency": cfg.display_currency,
    }


@router.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "ventureboard-api", "default_currency": "INR"}


@router.get("/metadata/classifications")
def get_classification_metadata() -> dict[str, Any]:
    return {
        "business_types": BUSINESS_TYPES,
        "business_models": BUSINESS_MODELS,
    }


@router.post("/metadata/suggest-classification")
def post_suggest_classification(payload: ClassificationSuggestionRequest) -> dict[str, Any]:
    return suggest_classification(
        business_idea=payload.business_idea,
        target_customer_segment=payload.target_customer_segment,
        offering_type=payload.offering_type,
    )


@router.get("/settings/scoring")
def get_scoring_settings(db: Session = Depends(get_db)) -> dict[str, Any]:
    cfg = _get_scoring_config(db)
    return {"weights": cfg.weights, "display_currency": cfg.display_currency}


@router.put("/settings/scoring")
def update_scoring_settings(
    payload: ScoringConfigUpdate, db: Session = Depends(get_db)
) -> dict[str, Any]:
    total = sum(payload.weights.values())
    if abs(total - 100.0) > 0.5:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Scoring weights must sum to 100% (currently {total:.1f}%).",
        )
    cfg = _get_scoring_config(db)
    cfg.weights = payload.weights
    cfg.display_currency = payload.display_currency
    db.commit()
    db.refresh(cfg)
    return {"weights": cfg.weights, "display_currency": cfg.display_currency}


@router.get("/startups")
def list_startups(db: Session = Depends(get_db)) -> dict[str, Any]:
    rows = db.scalars(
        select(StartupEvaluation).order_by(StartupEvaluation.updated_at.desc())
    ).all()
    items = []
    cfg = _get_scoring_config(db)
    for row in rows:
        inputs = extract_normalized_inputs(row)
        econ = compute_economics_analysis(inputs)
        fin = compute_financial_analysis(inputs)
        feas = compute_feasibility_assessment(row, inputs, econ, fin, weights=cfg.weights)
        q_sum = validate_and_summarize_answers(row.business_model, row.questionnaire_answers or {})
        items.append(
            {
                **StartupOut.model_validate(row).model_dump(mode="json"),
                "summary": {
                    "overall_score": feas["overall_score"],
                    "overall_status": feas["overall_status"],
                    "confidence_level": feas["confidence_level"],
                    "annual_revenue_inr": fin["summary"]["annual_revenue_inr"],
                    "recommended_capital_inr": fin["summary"]["recommended_capital_inr"],
                    "completion_pct": q_sum["completion_pct"],
                },
            }
        )
    return {"items": items, "count": len(items)}


@router.post("/startups", status_code=status.HTTP_201_CREATED)
def create_startup(payload: StartupCreate, db: Session = Depends(get_db)) -> dict[str, Any]:
    row = StartupEvaluation(
        startup_name=payload.startup_name.strip(),
        business_idea=payload.business_idea.strip(),
        industry=payload.industry.strip(),
        country=payload.country.strip(),
        state_region=payload.state_region.strip(),
        target_city_market=payload.target_city_market.strip(),
        offering_type=payload.offering_type,
        target_customer_segment=payload.target_customer_segment.strip(),
        business_type=payload.business_type,
        business_model=payload.business_model,
        available_capital_inr=payload.available_capital_inr,
        launch_timeline=payload.launch_timeline.strip(),
        questionnaire_answers={},
        questionnaire_completed=False,
        is_demo=False,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return _build_full_evaluation_bundle(db, row)


@router.post("/startups/demo-inr", status_code=status.HTTP_201_CREATED)
def create_isolated_inr_demo(db: Session = Depends(get_db)) -> dict[str, Any]:
    """Explicitly opt-in isolated Indian Rupee demo startup (clearly marked is_demo=True)."""
    existing = db.scalars(
        select(StartupEvaluation).where(StartupEvaluation.is_demo.is_(True))
    ).first()
    if existing:
        return _build_full_evaluation_bundle(db, existing)

    demo = StartupEvaluation(
        startup_name="KisanLedger (Demo Case)",
        business_idea="Cloud GST billing, mandi inventory, and credit-tracking SaaS for regional agri-input dealers across Maharashtra.",
        industry="AgriTech / SME SaaS",
        country="India",
        state_region="Maharashtra",
        target_city_market="Pune & Nashik",
        offering_type="Product",
        target_customer_segment="Regional agricultural input dealers & distributors",
        business_type="B2B",
        business_model="SaaS",
        available_capital_inr=1200000.0,  # ₹12,00,000
        launch_timeline="3–6 months",
        questionnaire_completed=True,
        is_demo=True,
        questionnaire_answers={
            "subscription_price_inr": {"value": 1499, "is_unknown": False},
            "expected_customers": {"value": 160, "is_unknown": False},
            "monthly_new_customers": {"value": 22, "is_unknown": False},
            "monthly_churn_pct": {"value": 3.5, "is_unknown": False},
            "development_cost_upfront_inr": {"value": 450000, "is_unknown": False},
            "hosting_cost_monthly_inr": {"value": 22000, "is_unknown": False},
            "monthly_marketing_budget_inr": {"value": 48000, "is_unknown": False},
            "monthly_operating_expenses_inr": {"value": 95000, "is_unknown": False},
            "has_hired_team": {"value": True, "is_unknown": False},
            "employee_count": {"value": 3, "is_unknown": False},
            "estimated_tam_inr": {"value": 450000000, "is_unknown": False},
            "competitor_count": {"value": 4, "is_unknown": False},
            "differentiation_strength": {"value": "4", "is_unknown": False},
            "founder_domain_experience_years": {"value": 4, "is_unknown": False},
            "technical_readiness": {"value": "4", "is_unknown": False},
            "regulatory_complexity": {"value": "2", "is_unknown": False},
        },
    )
    db.add(demo)
    db.commit()
    db.refresh(demo)
    return _build_full_evaluation_bundle(db, demo)


@router.get("/startups/{startup_id}")
def get_startup_evaluation(startup_id: str, db: Session = Depends(get_db)) -> dict[str, Any]:
    row = _get_or_404(db, startup_id)
    return _build_full_evaluation_bundle(db, row)


@router.patch("/startups/{startup_id}")
def update_startup(
    startup_id: str, payload: StartupUpdate, db: Session = Depends(get_db)
) -> dict[str, Any]:
    row = _get_or_404(db, startup_id)
    for field, val in payload.model_dump(exclude_unset=True).items():
        setattr(row, field, val)
    db.commit()
    db.refresh(row)
    return _build_full_evaluation_bundle(db, row)


@router.delete("/startups/{startup_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_startup(startup_id: str, db: Session = Depends(get_db)) -> None:
    row = _get_or_404(db, startup_id)
    db.delete(row)
    db.commit()


@router.get("/startups/{startup_id}/questionnaire")
def get_startup_questionnaire(startup_id: str, db: Session = Depends(get_db)) -> dict[str, Any]:
    row = _get_or_404(db, startup_id)
    answers = row.questionnaire_answers or {}
    questions = get_adaptive_questions(row.business_model, answers)
    summary = validate_and_summarize_answers(row.business_model, answers)
    return {
        "startup_id": row.id,
        "startup_name": row.startup_name,
        "business_type": row.business_type,
        "business_model": row.business_model,
        "questions": questions,
        "answers": answers,
        "summary": summary,
    }


@router.put("/startups/{startup_id}/questionnaire")
def save_startup_questionnaire(
    startup_id: str, payload: QuestionnaireSaveRequest, db: Session = Depends(get_db)
) -> dict[str, Any]:
    row = _get_or_404(db, startup_id)
    merged = dict(row.questionnaire_answers or {})
    for qid, ans in payload.answers.items():
        merged[qid] = ans.model_dump()

    validation = validate_and_summarize_answers(row.business_model, merged)
    if validation["validation_errors"]:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=validation["validation_errors"],
        )

    row.questionnaire_answers = merged
    if payload.mark_completed:
        row.questionnaire_completed = True
    db.commit()
    db.refresh(row)

    bundle = _build_full_evaluation_bundle(db, row)
    bundle["questions"] = get_adaptive_questions(row.business_model, merged)
    return bundle


@router.post("/startups/{startup_id}/recalculate")
def recalculate_financials(
    startup_id: str, payload: FinancialOverridesRequest, db: Session = Depends(get_db)
) -> dict[str, Any]:
    row = _get_or_404(db, startup_id)
    override_row = db.scalars(
        select(AssumptionOverride).where(AssumptionOverride.startup_id == startup_id)
    ).first()
    if not override_row:
        override_row = AssumptionOverride(startup_id=startup_id, overrides=payload.overrides)
        db.add(override_row)
    else:
        override_row.overrides = payload.overrides
    db.commit()
    return _build_full_evaluation_bundle(
        db, row, overrides=payload.overrides, growth_rate_monthly_pct=payload.growth_rate_monthly_pct
    )


@router.post("/startups/{startup_id}/simulate")
def simulate_scenarios(
    startup_id: str, payload: ScenarioSimulateRequest, db: Session = Depends(get_db)
) -> dict[str, Any]:
    """Run deterministic Base, Optimistic, Pessimistic, and Custom what-if simulations."""
    row = _get_or_404(db, startup_id)
    base_inputs = extract_normalized_inputs(row)

    def _run_variant(
        price_m: float,
        vol_m: float,
        mkt_m: float,
        fc_m: float,
        vc_m: float,
        churn_d: float,
        growth_m: float,
        cap_override: float | None = None,
    ) -> dict[str, Any]:
        ov: dict[str, Any] = {}
        if base_inputs.selling_price_per_unit_inr is not None:
            ov["selling_price_per_unit_inr"] = base_inputs.selling_price_per_unit_inr * price_m
        if base_inputs.monthly_volume_units is not None:
            ov["monthly_volume_units"] = max(1.0, base_inputs.monthly_volume_units * vol_m)
        if base_inputs.monthly_marketing_budget_inr is not None:
            ov["monthly_marketing_budget_inr"] = base_inputs.monthly_marketing_budget_inr * mkt_m
        if base_inputs.monthly_fixed_cost_inr is not None:
            ov["monthly_fixed_cost_inr"] = base_inputs.monthly_fixed_cost_inr * fc_m
        if base_inputs.variable_cost_per_unit_inr is not None:
            ov["variable_cost_per_unit_inr"] = base_inputs.variable_cost_per_unit_inr * vc_m
        if base_inputs.monthly_churn_pct is not None:
            ov["monthly_churn_pct"] = max(0.5, min(95.0, base_inputs.monthly_churn_pct + churn_d))
        if cap_override is not None:
            ov["available_capital_inr"] = cap_override

        variant_inputs = extract_normalized_inputs(row, overrides=ov)
        fin = compute_financial_analysis(variant_inputs, growth_rate_monthly_pct=growth_m)
        return {
            "summary": fin["summary"],
            "quarterly_cash_flow": fin["quarterly_cash_flow"],
        }

    base_case = _run_variant(1.0, 1.0, 1.0, 1.0, 1.0, 0.0, 4.0)
    optimistic = _run_variant(1.10, 1.25, 1.0, 0.95, 0.92, -1.0, 6.5)
    pessimistic = _run_variant(0.92, 0.72, 1.15, 1.10, 1.10, 1.5, 1.5)
    custom = _run_variant(
        payload.selling_price_multiplier,
        payload.volume_multiplier,
        payload.marketing_budget_multiplier,
        payload.fixed_cost_multiplier,
        payload.variable_cost_multiplier,
        payload.churn_delta_pct,
        payload.growth_rate_monthly_pct,
        payload.available_capital_inr,
    )

    return {
        "startup_id": row.id,
        "startup_name": row.startup_name,
        "currency": "INR",
        "scenarios": {
            "base": base_case,
            "optimistic": optimistic,
            "pessimistic": pessimistic,
            "custom": custom,
        },
    }

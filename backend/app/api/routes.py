"""FastAPI REST endpoints for VentureBoard discovery, 5-D classification, engines, and versions."""

from __future__ import annotations

from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.ai_agents.classification import (
    BUSINESS_OPERATING_MODELS,
    CUSTOMER_RELATIONSHIP_MODELS,
    DISTRIBUTION_CHANNELS,
    REVENUE_MODELS,
    SOURCING_FULFILMENT_MODELS,
    STARTUP_STAGES,
    _map_to_primary_engine_model,
    classify_business_idea,
)
from app.ai_agents.questionnaire import (
    estimate_research_fallback,
    get_adaptive_questions,
    parse_natural_language_answer,
    validate_and_summarize_answers,
)
from app.core.model_inputs import extract_normalized_inputs
from app.database.models import (
    AssumptionLedgerRecord,
    AssumptionOverride,
    BusinessClassificationRecord,
    EvaluationVersionRecord,
    QuestionnaireResponseRecord,
    QuestionnaireSessionRecord,
    ScoringConfiguration,
    StartupEvaluation,
    StartupProfileRecord,
)
from app.database.session import get_db
from app.economics.engine import compute_economics_analysis
from app.financial_analysis.engine import compute_financial_analysis
from app.reports.feasibility import DEFAULT_SCORING_WEIGHTS, compute_feasibility_assessment
from app.schemas.startup import (
    ClassificationPayload,
    FinancialOverridesRequest,
    IdeaClassifyRequest,
    QuestionnaireSaveRequest,
    ResearchQuestionRequest,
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
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Startup evaluation not found."
        )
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


def _get_engine_model(startup: StartupEvaluation) -> str:
    if startup.classification and startup.classification.primary_engine_model:
        return startup.classification.primary_engine_model
    return startup.business_model


def _sync_session_and_ledger(
    db: Session,
    startup: StartupEvaluation,
    q_summary: dict[str, Any],
    ledger_entries: list[dict[str, Any]],
) -> None:
    session_row = db.scalars(
        select(QuestionnaireSessionRecord).where(
            QuestionnaireSessionRecord.startup_id == startup.id
        )
    ).first()
    if not session_row:
        session_row = QuestionnaireSessionRecord(startup_id=startup.id)
        db.add(session_row)

    session_row.assessment_mode = startup.assessment_mode
    session_row.information_completeness_pct = q_summary["information_completeness_pct"]
    session_row.evidence_quality_pct = q_summary["evidence_quality_pct"]
    session_row.research_coverage_pct = q_summary["research_coverage_pct"]
    session_row.is_completed = startup.questionnaire_completed

    # Refresh Evidence & Assumption Ledger rows for this startup
    db.execute(
        delete(AssumptionLedgerRecord).where(
            AssumptionLedgerRecord.startup_id == startup.id
        )
    )
    for item in ledger_entries:
        db.add(
            AssumptionLedgerRecord(
                startup_id=startup.id,
                variable_key=item["variable_key"],
                label=item["label"],
                value_display=item["value_display"],
                numeric_value=item["numeric_value"],
                unit=item["unit"],
                info_status=item["info_status"],
                method=item["method"],
                source_name=item["source_name"],
                key_assumptions=item["key_assumptions"],
                confidence=item["confidence"],
            )
        )


def _save_version_snapshot(
    db: Session,
    startup: StartupEvaluation,
    bundle: dict[str, Any],
    note: str,
) -> None:
    db.add(
        EvaluationVersionRecord(
            startup_id=startup.id,
            version_number=startup.current_version,
            note=note,
            snapshot_summary={
                "overall_score": bundle["feasibility"]["overall_score"],
                "overall_status": bundle["feasibility"]["overall_status"],
                "information_completeness_pct": bundle["questionnaire_summary"][
                    "information_completeness_pct"
                ],
                "evidence_quality_pct": bundle["questionnaire_summary"]["evidence_quality_pct"],
                "annual_revenue_inr": bundle["financials"]["summary"]["annual_revenue_inr"],
                "recommended_capital_inr": bundle["financials"]["summary"][
                    "recommended_capital_inr"
                ],
            },
        )
    )


def _serialize_classification(startup: StartupEvaluation) -> dict[str, Any]:
    cls = startup.classification
    if not cls:
        return {
            "customer_relationships": [startup.business_type],
            "operating_models": [startup.business_model],
            "revenue_models": [],
            "distribution_channels": ["Undecided"],
            "sourcing_fulfilment_models": ["Undecided"],
            "primary_engine_model": startup.business_model,
            "confirmed_by_user": False,
            "classification_source": "rule_validated",
            "notes": [],
        }
    return {
        "customer_relationships": cls.customer_relationships,
        "operating_models": cls.operating_models,
        "revenue_models": cls.revenue_models,
        "distribution_channels": cls.distribution_channels,
        "sourcing_fulfilment_models": cls.sourcing_fulfilment_models,
        "primary_engine_model": cls.primary_engine_model,
        "confirmed_by_user": cls.confirmed_by_user,
        "classification_source": cls.classification_source,
        "notes": cls.notes,
    }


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

    engine_model = _get_engine_model(startup)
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
        engine_model,
        startup.questionnaire_answers or {},
        startup_stage=startup.startup_stage,
        assessment_mode=startup.assessment_mode,
    )

    profile = startup.profile
    versions = db.scalars(
        select(EvaluationVersionRecord)
        .where(EvaluationVersionRecord.startup_id == startup.id)
        .order_by(EvaluationVersionRecord.version_number.desc())
    ).all()

    return {
        "startup": StartupOut.model_validate(startup).model_dump(mode="json"),
        "classification": _serialize_classification(startup),
        "profile": {
            "problem_summary": profile.problem_summary if profile else startup.problem_statement,
            "value_proposition": profile.value_proposition if profile else "",
            "possible_customer_segments": profile.possible_customer_segments if profile else [],
            "extracted_hints": profile.extracted_hints if profile else {},
        },
        "questionnaire_summary": questionnaire_summary,
        "economics": economics,
        "financials": financials,
        "feasibility": feasibility,
        "scoring_weights": cfg.weights,
        "display_currency": cfg.display_currency,
        "versions": [
            {
                "version_number": v.version_number,
                "note": v.note,
                "snapshot_summary": v.snapshot_summary,
                "created_at": v.created_at.isoformat(),
            }
            for v in versions
        ],
    }


@router.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "ventureboard-api", "default_currency": "INR"}


@router.get("/metadata/classifications")
def get_classification_metadata() -> dict[str, Any]:
    return {
        "customer_relationships": CUSTOMER_RELATIONSHIP_MODELS,
        "operating_models": BUSINESS_OPERATING_MODELS,
        "revenue_models": REVENUE_MODELS,
        "distribution_channels": DISTRIBUTION_CHANNELS,
        "sourcing_fulfilment_models": SOURCING_FULFILMENT_MODELS,
        "startup_stages": STARTUP_STAGES,
    }


@router.post("/metadata/classify-idea")
def post_classify_idea(payload: IdeaClassifyRequest) -> dict[str, Any]:
    return classify_business_idea(
        business_idea=payload.business_idea,
        problem_statement=payload.problem_statement,
        intended_customers=payload.intended_customers,
        target_geography=payload.target_geography,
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
        engine_model = _get_engine_model(row)
        inputs = extract_normalized_inputs(row)
        econ = compute_economics_analysis(inputs)
        fin = compute_financial_analysis(inputs)
        feas = compute_feasibility_assessment(row, inputs, econ, fin, weights=cfg.weights)
        q_sum = validate_and_summarize_answers(
            engine_model,
            row.questionnaire_answers or {},
            startup_stage=row.startup_stage,
            assessment_mode=row.assessment_mode,
        )
        items.append(
            {
                **StartupOut.model_validate(row).model_dump(mode="json"),
                "classification": _serialize_classification(row),
                "summary": {
                    "overall_score": feas["overall_score"],
                    "overall_status": feas["overall_status"],
                    "confidence_level": feas["confidence_level"],
                    "annual_revenue_inr": fin["summary"]["annual_revenue_inr"],
                    "recommended_capital_inr": fin["summary"]["recommended_capital_inr"],
                    "completion_pct": q_sum["information_completeness_pct"],
                    "information_completeness_pct": q_sum["information_completeness_pct"],
                    "evidence_quality_pct": q_sum["evidence_quality_pct"],
                    "research_coverage_pct": q_sum["research_coverage_pct"],
                },
            }
        )
    return {"items": items, "count": len(items)}


@router.post("/startups", status_code=status.HTTP_201_CREATED)
def create_startup(payload: StartupCreate, db: Session = Depends(get_db)) -> dict[str, Any]:
    classified = classify_business_idea(
        business_idea=payload.business_idea,
        problem_statement=payload.problem_statement,
        intended_customers=payload.intended_customers,
        target_geography=payload.target_city_market,
    )

    if payload.classification:
        cust_rels = payload.classification.customer_relationships
        op_models = payload.classification.operating_models
        rev_models = payload.classification.revenue_models
        dist_channels = payload.classification.distribution_channels
        sourcing_models = payload.classification.sourcing_fulfilment_models
        primary_engine = (
            payload.classification.primary_engine_model
            or _map_to_primary_engine_model(op_models, rev_models)
        )
        confirmed = payload.classification.confirmed_by_user
    else:
        cust_rels = classified["customer_relationships"]
        op_models = classified["operating_models"]
        rev_models = classified["revenue_models"]
        dist_channels = classified["distribution_channels"]
        sourcing_models = classified["sourcing_fulfilment_models"]
        primary_engine = classified["primary_engine_model"]
        confirmed = False

    derived_name = payload.startup_name.strip()
    if not derived_name:
        words = [w for w in payload.business_idea.strip().split() if w.isalnum()][:4]
        derived_name = (" ".join(words) or "Untitled Venture").title()

    budget_val = (
        payload.available_capital_inr
        if payload.available_capital_inr is not None
        else classified.get("extracted_budget_inr")
    )

    row = StartupEvaluation(
        startup_name=derived_name,
        business_idea=payload.business_idea.strip(),
        problem_statement=payload.problem_statement.strip() or classified["problem_summary"],
        industry=(payload.industry or classified["industry"]).strip(),
        country=payload.country.strip() or "India",
        state_region=payload.state_region.strip() or "Pan-India",
        target_city_market=payload.target_city_market.strip() or "India",
        offering_type=(payload.offering_type or classified["offering_type"]).strip(),
        target_customer_segment=(
            payload.intended_customers.strip()
            or (classified["possible_customer_segments"][0] if classified["possible_customer_segments"] else "General Target Customers")
        ),
        business_type=" + ".join(cust_rels[:2]),
        business_model=op_models[0] if op_models else primary_engine,
        startup_stage=payload.startup_stage,
        assessment_mode=payload.assessment_mode,
        budget_status="known" if budget_val is not None else payload.budget_status,
        available_capital_inr=budget_val,
        launch_timeline=payload.launch_timeline.strip() or "Not decided",
        questionnaire_answers={},
        questionnaire_completed=False,
        current_version=1,
        is_demo=False,
    )
    db.add(row)
    db.flush()

    db.add(
        BusinessClassificationRecord(
            startup_id=row.id,
            customer_relationships=cust_rels,
            operating_models=op_models,
            revenue_models=rev_models,
            distribution_channels=dist_channels,
            sourcing_fulfilment_models=sourcing_models,
            primary_engine_model=primary_engine,
            confirmed_by_user=confirmed,
            classification_source=classified["classification_source"],
            notes=classified["notes"],
        )
    )
    db.add(
        StartupProfileRecord(
            startup_id=row.id,
            problem_summary=classified["problem_summary"],
            value_proposition=classified["value_proposition"],
            possible_customer_segments=classified["possible_customer_segments"],
            extracted_hints={"extracted_budget_inr": classified.get("extracted_budget_inr")},
        )
    )
    db.commit()
    db.refresh(row)

    bundle = _build_full_evaluation_bundle(db, row)
    _sync_session_and_ledger(
        db, row, bundle["questionnaire_summary"], bundle["financials"]["evidence_ledger"]
    )
    _save_version_snapshot(db, row, bundle, note="Initial discovery profile created")
    db.commit()
    return _build_full_evaluation_bundle(db, row)


@router.put("/startups/{startup_id}/classification")
def update_startup_classification(
    startup_id: str, payload: ClassificationPayload, db: Session = Depends(get_db)
) -> dict[str, Any]:
    row = _get_or_404(db, startup_id)
    cls = row.classification
    if not cls:
        cls = BusinessClassificationRecord(startup_id=row.id)
        db.add(cls)

    primary_engine = (
        payload.primary_engine_model
        or _map_to_primary_engine_model(payload.operating_models, payload.revenue_models)
    )
    cls.customer_relationships = payload.customer_relationships
    cls.operating_models = payload.operating_models
    cls.revenue_models = payload.revenue_models
    cls.distribution_channels = payload.distribution_channels
    cls.sourcing_fulfilment_models = payload.sourcing_fulfilment_models
    cls.primary_engine_model = primary_engine
    cls.confirmed_by_user = payload.confirmed_by_user

    row.business_type = " + ".join(payload.customer_relationships[:2])
    row.business_model = payload.operating_models[0] if payload.operating_models else primary_engine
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
        problem_statement="Agri-input dealers struggle with manual GST reconciliation and seasonal credit tracking.",
        industry="AgriTech / SME SaaS",
        country="India",
        state_region="Maharashtra",
        target_city_market="Pune & Nashik",
        offering_type="Product",
        target_customer_segment="Regional agricultural input dealers & distributors",
        business_type="B2B",
        business_model="SaaS",
        startup_stage="Pre-Revenue",
        assessment_mode="detailed",
        budget_status="known",
        available_capital_inr=1200000.0,
        launch_timeline="3–6 months",
        questionnaire_completed=True,
        current_version=1,
        is_demo=True,
        questionnaire_answers={
            "subscription_price_inr": {"value": 1499, "is_unknown": False, "status": "USER-PROVIDED"},
            "expected_customers": {"value": 160, "is_unknown": False, "status": "USER-PROVIDED"},
            "monthly_new_customers": {"value": 22, "is_unknown": False, "status": "USER-PROVIDED"},
            "monthly_churn_pct": {"value": 3.5, "is_unknown": False, "status": "USER-PROVIDED"},
            "development_cost_upfront_inr": {"value": 450000, "is_unknown": False, "status": "USER-PROVIDED"},
            "hosting_cost_monthly_inr": {"value": 22000, "is_unknown": False, "status": "USER-PROVIDED"},
            "monthly_marketing_budget_inr": {"value": 48000, "is_unknown": False, "status": "USER-PROVIDED"},
            "monthly_operating_expenses_inr": {"value": 95000, "is_unknown": False, "status": "USER-PROVIDED"},
            "has_hired_team": {"value": True, "is_unknown": False, "status": "USER-PROVIDED"},
            "employee_count": {"value": 3, "is_unknown": False, "status": "USER-PROVIDED"},
            "estimated_tam_inr": {"value": 450000000, "is_unknown": False, "status": "AI-ESTIMATED"},
            "competitor_count": {"value": 4, "is_unknown": False, "status": "USER-PROVIDED"},
            "differentiation_strength": {"value": "4", "is_unknown": False, "status": "USER-PROVIDED"},
            "founder_domain_experience_years": {"value": 4, "is_unknown": False, "status": "USER-PROVIDED"},
            "technical_readiness": {"value": "4", "is_unknown": False, "status": "USER-PROVIDED"},
            "regulatory_complexity": {"value": "2", "is_unknown": False, "status": "USER-PROVIDED"},
        },
    )
    db.add(demo)
    db.flush()
    db.add(
        BusinessClassificationRecord(
            startup_id=demo.id,
            customer_relationships=["B2B"],
            operating_models=["SaaS"],
            revenue_models=["Monthly Subscription", "Annual Subscription"],
            distribution_channels=["Direct Sales Team", "Own Website"],
            sourcing_fulfilment_models=["Digital Delivery"],
            primary_engine_model="SaaS",
            confirmed_by_user=True,
            classification_source="rule_validated",
            notes=["Isolated INR demo benchmark."],
        )
    )
    db.add(
        StartupProfileRecord(
            startup_id=demo.id,
            problem_summary=demo.problem_statement,
            value_proposition="Automated GST & credit ledger SaaS built for regional agri-dealers.",
            possible_customer_segments=[demo.target_customer_segment],
            extracted_hints={},
        )
    )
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
def get_startup_questionnaire(
    startup_id: str,
    mode: str | None = None,
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    row = _get_or_404(db, startup_id)
    if mode in ("quick", "detailed") and mode != row.assessment_mode:
        row.assessment_mode = mode
        db.commit()
        db.refresh(row)

    answers = row.questionnaire_answers or {}
    engine_model = _get_engine_model(row)
    questions = get_adaptive_questions(
        engine_model,
        answers,
        startup_stage=row.startup_stage,
        assessment_mode=row.assessment_mode,
    )
    summary = validate_and_summarize_answers(
        engine_model,
        answers,
        startup_stage=row.startup_stage,
        assessment_mode=row.assessment_mode,
    )
    return {
        "startup_id": row.id,
        "startup_name": row.startup_name,
        "business_type": row.business_type,
        "business_model": row.business_model,
        "primary_engine_model": engine_model,
        "startup_stage": row.startup_stage,
        "assessment_mode": row.assessment_mode,
        "classification": _serialize_classification(row),
        "questions": questions,
        "answers": answers,
        "summary": summary,
    }


@router.put("/startups/{startup_id}/questionnaire")
def save_startup_questionnaire(
    startup_id: str, payload: QuestionnaireSaveRequest, db: Session = Depends(get_db)
) -> dict[str, Any]:
    row = _get_or_404(db, startup_id)
    if payload.assessment_mode in ("quick", "detailed"):
        row.assessment_mode = payload.assessment_mode

    engine_model = _get_engine_model(row)
    q_catalog = {
        q["id"]: q
        for q in get_adaptive_questions(
            engine_model,
            row.questionnaire_answers or {},
            startup_stage=row.startup_stage,
            assessment_mode=row.assessment_mode,
        )
    }

    merged = dict(row.questionnaire_answers or {})
    for qid, ans in payload.answers.items():
        dumped = ans.model_dump()
        q_spec = q_catalog.get(qid)

        # Parse natural-language input if numeric value omitted
        if (
            (dumped["value"] is None or dumped["value"] == "")
            and dumped.get("answer_text")
            and q_spec
            and q_spec["input_type"] in ("currency_inr", "number", "percentage")
        ):
            parsed = parse_natural_language_answer(dumped["answer_text"], q_spec["input_type"])
            if parsed is not None:
                dumped["value"] = parsed

        # Enforce accurate provenance status
        if dumped.get("is_unknown"):
            dumped["status"] = "UNKNOWN"
            dumped["value"] = None
        elif dumped.get("research_requested") and (dumped["value"] is None or dumped["value"] == ""):
            dumped["status"] = "RESEARCH_REQUESTED"
        elif dumped["status"] not in ("AI-ESTIMATED", "RESEARCHED ESTIMATE", "EXTERNALLY VERIFIED"):
            if dumped["value"] is not None and dumped["value"] != "":
                dumped["status"] = "USER-PROVIDED"
            else:
                dumped["status"] = "UNKNOWN"

        merged[qid] = dumped

    validation = validate_and_summarize_answers(
        engine_model,
        merged,
        startup_stage=row.startup_stage,
        assessment_mode=row.assessment_mode,
    )
    if validation["validation_errors"]:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=validation["validation_errors"],
        )

    row.questionnaire_answers = merged
    if payload.mark_completed:
        row.questionnaire_completed = True
        row.current_version = (row.current_version or 1) + 1

    # Sync normalized QuestionnaireResponseRecord rows
    db.execute(
        delete(QuestionnaireResponseRecord).where(
            QuestionnaireResponseRecord.startup_id == row.id
        )
    )
    for qid, entry in merged.items():
        q_label = q_catalog[qid]["label"] if qid in q_catalog else qid
        raw_val = entry.get("value")
        num_val = None
        if isinstance(raw_val, (int, float)) and not isinstance(raw_val, bool):
            num_val = float(raw_val)
        db.add(
            QuestionnaireResponseRecord(
                startup_id=row.id,
                question_id=qid,
                question_text=q_label,
                answer_text=str(entry.get("answer_text") or (raw_val if raw_val is not None else "")),
                numeric_value=num_val,
                status=entry.get("status") or "UNKNOWN",
            )
        )

    db.commit()
    db.refresh(row)

    bundle = _build_full_evaluation_bundle(db, row)
    _sync_session_and_ledger(
        db, row, bundle["questionnaire_summary"], bundle["financials"]["evidence_ledger"]
    )
    if payload.mark_completed:
        _save_version_snapshot(
            db,
            row,
            bundle,
            note=payload.version_note or f"Discovery questionnaire v{row.current_version}",
        )
    db.commit()

    bundle = _build_full_evaluation_bundle(db, row)
    bundle["questions"] = get_adaptive_questions(
        engine_model,
        merged,
        startup_stage=row.startup_stage,
        assessment_mode=row.assessment_mode,
    )
    return bundle


@router.post("/startups/{startup_id}/questionnaire/research")
def research_missing_questions(
    startup_id: str, payload: ResearchQuestionRequest, db: Session = Depends(get_db)
) -> dict[str, Any]:
    """Generate explicitly labelled AI-ESTIMATED benchmarks for requested/unanswered items."""
    row = _get_or_404(db, startup_id)
    engine_model = _get_engine_model(row)
    merged = dict(row.questionnaire_answers or {})
    questions = get_adaptive_questions(
        engine_model,
        merged,
        startup_stage=row.startup_stage,
        assessment_mode=row.assessment_mode,
    )

    targets = (
        [q for q in questions if q["id"] == payload.question_id]
        if payload.question_id
        else [
            q
            for q in questions
            if not isinstance(merged.get(q["id"]), dict)
            or merged[q["id"]].get("value") in (None, "")
            or merged[q["id"]].get("is_unknown")
        ]
    )

    applied: list[dict[str, Any]] = []
    for q in targets:
        est = estimate_research_fallback(q, engine_model, merged)
        if est["estimated_value"] is not None:
            merged[q["id"]] = {
                "value": est["estimated_value"],
                "answer_text": str(est["estimated_value"]),
                "is_unknown": False,
                "research_requested": True,
                "status": "AI-ESTIMATED",
                "note": est["rationale"],
            }
            applied.append(est)

    row.questionnaire_answers = merged
    db.commit()
    db.refresh(row)

    bundle = _build_full_evaluation_bundle(db, row)
    _sync_session_and_ledger(
        db, row, bundle["questionnaire_summary"], bundle["financials"]["evidence_ledger"]
    )
    db.commit()

    bundle = _build_full_evaluation_bundle(db, row)
    bundle["questions"] = get_adaptive_questions(
        engine_model,
        merged,
        startup_stage=row.startup_stage,
        assessment_mode=row.assessment_mode,
    )
    bundle["research_applied"] = applied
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

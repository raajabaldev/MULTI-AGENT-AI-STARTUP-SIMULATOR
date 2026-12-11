"""Transparent, configurable 6-pillar Feasibility Assessment Engine (zero LLM guessing)."""

from __future__ import annotations

from typing import Any

from app.core.model_inputs import NormalizedStartupInputs


DEFAULT_SCORING_WEIGHTS: dict[str, float] = {
    "market": 20.0,
    "financial": 25.0,
    "technical": 15.0,
    "operational": 15.0,
    "competitive": 15.0,
    "risk": 10.0,
}


def _clamp(val: float, lo: float = 0.0, hi: float = 100.0) -> float:
    return max(lo, min(hi, val))


def compute_feasibility_assessment(
    startup: Any,
    inputs: NormalizedStartupInputs,
    economics: dict[str, Any],
    financials: dict[str, Any],
    weights: dict[str, float] | None = None,
) -> dict[str, Any]:
    """Score the 6 feasibility pillars strictly from stored inputs and calculated indicators."""
    w = weights or DEFAULT_SCORING_WEIGHTS
    fin_sum = financials["summary"]
    econ_sum = economics["summary"]

    pillars: list[dict[str, Any]] = []
    all_positives: list[str] = []
    all_negatives: list[str] = []
    all_missing: list[str] = list(inputs.missing_inputs)
    warnings: list[str] = []
    recommended_actions: list[str] = []

    # 1. Market Feasibility
    mkt_points: list[float] = []
    mkt_pos: list[str] = []
    mkt_neg: list[str] = []
    mkt_missing: list[str] = []

    if startup.target_customer_segment and startup.target_city_market:
        mkt_points.append(72.0)
        mkt_pos.append(
            f"Defined target segment ({startup.target_customer_segment}) in {startup.target_city_market}, {startup.state_region}."
        )
    if inputs.estimated_tam_inr is not None:
        if inputs.estimated_tam_inr >= 100_000_000:  # >= ₹10 crore
            mkt_points.append(85.0)
            mkt_pos.append("Large addressable market opportunity (>= ₹10 crore annual spend).")
        elif inputs.estimated_tam_inr >= 10_000_000:  # >= ₹1 crore
            mkt_points.append(68.0)
        else:
            mkt_points.append(48.0)
            mkt_neg.append("Addressable market estimate appears narrow (< ₹1 crore/year).")
    else:
        mkt_missing.append("Estimated annual target market size (₹)")

    if fin_sum["annual_revenue_inr"] is not None:
        if fin_sum["annual_revenue_inr"] > 0:
            mkt_points.append(74.0)
    else:
        mkt_missing.append("Expected pricing and monthly customer/unit volume")

    mkt_score = round(sum(mkt_points) / len(mkt_points), 1) if len(mkt_points) >= 2 else None
    pillars.append(
        {
            "key": "market",
            "name": "Market Feasibility",
            "weight_pct": w.get("market", 20.0),
            "score": mkt_score,
            "status": "evaluated" if mkt_score is not None else "Insufficient information",
            "explanation": (
                "Derived from target segment clarity, estimated market size, and projected Year-1 demand."
                if mkt_score is not None
                else "Insufficient information: provide pricing, expected volume, or estimated market size."
            ),
            "positive_factors": mkt_pos,
            "negative_factors": mkt_neg,
            "missing_inputs": mkt_missing,
        }
    )

    # 2. Financial Feasibility
    fin_points: list[float] = []
    fin_pos: list[str] = []
    fin_neg: list[str] = []
    fin_missing: list[str] = []

    gm = fin_sum["gross_margin_pct"]
    nm = fin_sum["net_margin_pct"]
    ltv_cac = fin_sum["ltv_cac_ratio"]
    cap_gap = fin_sum["capital_gap_inr"]
    bep_month = fin_sum["break_even_month"]

    if gm is not None:
        if gm >= 60:
            fin_points.append(88.0)
            fin_pos.append(f"Healthy gross margin ({gm}%) supports scalable unit economics.")
        elif gm >= 35:
            fin_points.append(70.0)
            fin_pos.append(f"Moderate gross margin ({gm}%).")
        elif gm > 0:
            fin_points.append(45.0)
            fin_neg.append(f"Thin gross margin ({gm}%) leaves little cushion for fixed overhead.")
        else:
            fin_points.append(15.0)
            fin_neg.append(f"Negative gross margin ({gm}%): direct costs exceed selling price.")
    else:
        fin_missing.append("Gross margin inputs (Price & Variable Cost)")

    if nm is not None:
        if nm >= 20:
            fin_points.append(86.0)
            fin_pos.append(f"Strong steady-state net operating margin ({nm}%).")
        elif nm >= 5:
            fin_points.append(68.0)
        elif nm >= 0:
            fin_points.append(52.0)
            fin_neg.append("Near-zero operating net margin at target Year-1 volume.")
        else:
            fin_points.append(25.0)
            fin_neg.append(f"Operating loss at target Year-1 volume ({nm}% net margin).")
            warnings.append("Steady-state monthly expenses exceed projected monthly revenue.")
    else:
        fin_missing.append("Net margin inputs (Monthly Revenue & Fixed Costs)")

    if cap_gap is not None:
        if cap_gap >= 0:
            fin_points.append(84.0)
            fin_pos.append("Available capital covers upfront CapEx and projected launch trough deficit.")
        else:
            fin_points.append(35.0)
            fin_neg.append(f"Projected funding shortfall of ₹{abs(cap_gap):,.0f} relative to peak cash trough.")
            warnings.append("Available capital may run out before reaching break-even.")
            recommended_actions.append(
                "Reduce initial fixed burn, phase CapEx, or secure bridge capital to cover the funding gap."
            )
    else:
        fin_missing.append("Available startup capital & CapEx")

    if ltv_cac is not None:
        if ltv_cac >= 3.0:
            fin_points.append(88.0)
            fin_pos.append(f"Strong LTV:CAC ratio ({ltv_cac}× >= 3.0× benchmark).")
        elif ltv_cac >= 1.5:
            fin_points.append(64.0)
        else:
            fin_points.append(35.0)
            fin_neg.append(f"Weak LTV:CAC ratio ({ltv_cac}× < 1.5×): acquisition spend outpaces lifetime value.")
            recommended_actions.append("Lower CAC via organic/referral channels or improve retention before scaling ads.")

    if bep_month is not None:
        if bep_month <= 12:
            fin_points.append(82.0)
            fin_pos.append(f"Cumulative break-even reached within Year 1 (Month {bep_month}).")
        elif bep_month <= 24:
            fin_points.append(64.0)
        else:
            fin_points.append(40.0)
            fin_neg.append("Cumulative break-even extends beyond 24 months.")

    fin_score = round(sum(fin_points) / len(fin_points), 1) if len(fin_points) >= 2 else None
    pillars.append(
        {
            "key": "financial",
            "name": "Financial Feasibility",
            "weight_pct": w.get("financial", 25.0),
            "score": fin_score,
            "status": "evaluated" if fin_score is not None else "Insufficient information",
            "explanation": (
                "Calculated from gross/net margins, capital adequacy vs. trough cash burn, LTV:CAC, and break-even horizon."
                if fin_score is not None
                else "Insufficient information: complete revenue, cost, and capital inputs to score financial viability."
            ),
            "positive_factors": fin_pos,
            "negative_factors": fin_neg,
            "missing_inputs": fin_missing,
        }
    )

    # 3. Technical Feasibility
    tech_points: list[float] = []
    tech_pos: list[str] = []
    tech_neg: list[str] = []
    tech_missing: list[str] = []

    if inputs.technical_readiness is not None:
        score_tr = _clamp(inputs.technical_readiness * 18.0 + 10.0)
        tech_points.append(score_tr)
        if inputs.technical_readiness >= 4:
            tech_pos.append("Working prototype, validated stack, or production setup already underway.")
        elif inputs.technical_readiness <= 2:
            tech_neg.append("Core product/technology is still at early concept stage.")
            recommended_actions.append("Build and test a low-cost MVP/pilot before committing full development CapEx.")
    else:
        tech_missing.append("Technical / production readiness (1-5)")

    if inputs.founder_experience_years is not None:
        exp_score = _clamp(50.0 + inputs.founder_experience_years * 7.5, 45.0, 92.0)
        tech_points.append(exp_score)
        if inputs.founder_experience_years >= 3:
            tech_pos.append(f"Founder/team brings {inputs.founder_experience_years:g} years of domain experience.")
        elif inputs.founder_experience_years < 1:
            tech_neg.append("Limited prior industry experience (< 1 year); technical advisors recommended.")
    else:
        tech_missing.append("Founder domain experience (years)")

    tech_score = round(sum(tech_points) / len(tech_points), 1) if len(tech_points) >= 1 else None
    pillars.append(
        {
            "key": "technical",
            "name": "Technical Feasibility",
            "weight_pct": w.get("technical", 15.0),
            "score": tech_score,
            "status": "evaluated" if tech_score is not None else "Insufficient information",
            "explanation": (
                "Based on current prototype/production readiness and founder technical/domain experience."
                if tech_score is not None
                else "Insufficient information: answer Technical Readiness and Founder Experience questions."
            ),
            "positive_factors": tech_pos,
            "negative_factors": tech_neg,
            "missing_inputs": tech_missing,
        }
    )

    # 4. Operational Feasibility
    op_points: list[float] = []
    op_pos: list[str] = []
    op_neg: list[str] = []
    op_missing: list[str] = []

    if inputs.business_model == "Manufacturing":
        cap = inputs.production_capacity
        vol = inputs.monthly_volume_units
        if cap is not None and vol is not None and cap > 0:
            util = (vol / cap) * 100.0
            if util <= 85:
                op_points.append(82.0)
                op_pos.append(f"Capacity utilization ({util:.0f}%) leaves buffer for demand spikes.")
            elif util <= 100:
                op_points.append(66.0)
            else:
                op_points.append(30.0)
                op_neg.append(f"Planned output exceeds stated capacity ({util:.0f}% utilization).")
                warnings.append("Production target exceeds stated plant capacity.")
        else:
            op_missing.append("Production capacity and expected monthly units")
    else:
        if inputs.monthly_fixed_cost_inr is not None and inputs.monthly_volume_units is not None:
            op_points.append(74.0)
            op_pos.append("Operating overhead and delivery volume assumptions are quantified.")
        else:
            op_missing.append("Monthly operating expenses and expected delivery volume")

    if startup.launch_timeline:
        op_points.append(72.0)

    op_score = round(sum(op_points) / len(op_points), 1) if len(op_points) >= 2 else None
    pillars.append(
        {
            "key": "operational",
            "name": "Operational Feasibility",
            "weight_pct": w.get("operational", 15.0),
            "score": op_score,
            "status": "evaluated" if op_score is not None else "Insufficient information",
            "explanation": (
                "Assesses capacity alignment, operating cost structure, and launch timeline realism."
                if op_score is not None
                else "Insufficient information: provide operating expense and capacity/volume details."
            ),
            "positive_factors": op_pos,
            "negative_factors": op_neg,
            "missing_inputs": op_missing,
        }
    )

    # 5. Competitive Feasibility
    comp_points: list[float] = []
    comp_pos: list[str] = []
    comp_neg: list[str] = []
    comp_missing: list[str] = []

    if inputs.competitor_count is not None:
        if inputs.competitor_count <= 3:
            comp_points.append(82.0)
            comp_pos.append(f"Low direct competitor density ({int(inputs.competitor_count)} identified).")
        elif inputs.competitor_count <= 10:
            comp_points.append(66.0)
        else:
            comp_points.append(45.0)
            comp_neg.append(f"Crowded market ({int(inputs.competitor_count)} direct competitors) raises CAC pressure.")
    else:
        comp_missing.append("Number of direct competitors")

    if inputs.differentiation_strength is not None:
        comp_points.append(_clamp(inputs.differentiation_strength * 18.0 + 8.0))
        if inputs.differentiation_strength >= 4:
            comp_pos.append("Strong differentiation moat against existing alternatives.")
        elif inputs.differentiation_strength <= 2:
            comp_neg.append("Low differentiation increases vulnerability to price wars.")
            recommended_actions.append("Sharpen niche positioning or workflow integration to avoid competing solely on price.")
    else:
        comp_missing.append("Differentiation strength (1-5)")

    comp_score = round(sum(comp_points) / len(comp_points), 1) if len(comp_points) >= 1 else None
    pillars.append(
        {
            "key": "competitive",
            "name": "Competitive Feasibility",
            "weight_pct": w.get("competitive", 15.0),
            "score": comp_score,
            "status": "evaluated" if comp_score is not None else "Insufficient information",
            "explanation": (
                "Evaluates direct competitor density alongside product/service differentiation strength."
                if comp_score is not None
                else "Insufficient information: specify competitor count and differentiation strength."
            ),
            "positive_factors": comp_pos,
            "negative_factors": comp_neg,
            "missing_inputs": comp_missing,
        }
    )

    # 6. Business Risk (Higher score = stronger risk posture / lower unmitigated risk)
    risk_points: list[float] = []
    risk_pos: list[str] = []
    risk_neg: list[str] = []
    risk_missing: list[str] = []

    if inputs.regulatory_complexity is not None:
        reg_score = _clamp(105.0 - inputs.regulatory_complexity * 15.0)
        risk_points.append(reg_score)
        if inputs.regulatory_complexity >= 4:
            risk_neg.append("High regulatory/licensing burden may delay commercial go-live.")
            recommended_actions.append("Budget dedicated compliance timeline and legal review before launch.")
        else:
            risk_pos.append("Manageable regulatory and licensing complexity.")
    else:
        risk_missing.append("Regulatory / licensing complexity (1-5)")

    runway = fin_sum["cash_runway_months"]
    if isinstance(runway, (int, float)):
        if runway >= 12:
            risk_points.append(82.0)
        elif runway >= 6:
            risk_points.append(58.0)
            risk_neg.append(f"Moderate cash runway ({runway} months) leaves narrow margin for sales delays.")
        else:
            risk_points.append(28.0)
            risk_neg.append(f"Short cash runway ({runway} months) creates acute liquidity risk.")
            warnings.append(f"Cash runway is only {runway} months at projected launch burn rate.")
    elif isinstance(runway, str):
        risk_points.append(88.0)
        risk_pos.append("Cash-flow positive from early launch reduces liquidity risk.")
    else:
        risk_missing.append("Runway inputs (Capital, Revenue, Burn)")

    if len(inputs.unknown_inputs) >= 3:
        risk_points.append(45.0)
        risk_neg.append(f"{len(inputs.unknown_inputs)} key questionnaire inputs remain marked Unknown.")
        recommended_actions.append("Validate unknown cost/demand inputs through customer discovery interviews.")

    risk_score = round(sum(risk_points) / len(risk_points), 1) if len(risk_points) >= 1 else None
    pillars.append(
        {
            "key": "risk",
            "name": "Business Risk Posture",
            "weight_pct": w.get("risk", 10.0),
            "score": risk_score,
            "status": "evaluated" if risk_score is not None else "Insufficient information",
            "explanation": (
                "Higher score indicates lower unmitigated risk across regulatory burden, runway buffer, and data certainty."
                if risk_score is not None
                else "Insufficient information: provide regulatory complexity and financial runway inputs."
            ),
            "positive_factors": risk_pos,
            "negative_factors": risk_neg,
            "missing_inputs": risk_missing,
        }
    )

    for p_item in pillars:
        all_positives.extend(p_item["positive_factors"])
        all_negatives.extend(p_item["negative_factors"])
        all_missing.extend(p_item["missing_inputs"])

    evaluated_pillars = [p for p in pillars if p["score"] is not None]
    evidence_quality_pct = round((len(evaluated_pillars) / len(pillars)) * 100.0, 0)

    # Require financial pillar + at least 4 of 6 pillars to report an Overall Feasibility Score
    overall_score: float | None = None
    if len(evaluated_pillars) >= 4 and fin_score is not None:
        total_w = sum(p["weight_pct"] for p in evaluated_pillars)
        if total_w > 0:
            overall_score = round(
                sum(p["score"] * p["weight_pct"] for p in evaluated_pillars) / total_w,
                1,
            )

    if overall_score is None:
        overall_status = "Insufficient information"
        confidence = "Insufficient"
        verdict = "Insufficient Information — Complete core financial and readiness questions to compute an overall feasibility score."
    else:
        overall_status = "evaluated"
        if len(evaluated_pillars) == 6 and len(inputs.unknown_inputs) == 0:
            confidence = "High"
        elif len(evaluated_pillars) >= 5 and len(inputs.unknown_inputs) <= 2:
            confidence = "Medium"
        else:
            confidence = "Low"

        if overall_score >= 75:
            verdict = "Strong Feasibility — Unit economics and readiness indicators support proceeding to pilot execution."
        elif overall_score >= 58:
            verdict = "Moderate Feasibility — Viable foundation, but key financial or competitive risks require mitigation."
        else:
            verdict = "High Risk / Weak Feasibility — Rework pricing, cost structure, or capital plan prior to launch."

    if not recommended_actions:
        recommended_actions.append(
            "Validate customer willingness to pay with 5–10 real prospect interviews before scaling fixed overhead."
        )

    # Deterministic Entrepreneurial Responsibilities & Advisory (no fake LLM claims)
    responsibilities_by_model = {
        "SaaS": [
            "Lead early founder-led customer discovery and onboarding of the first 10–20 accounts.",
            "Manage product roadmap prioritization and cloud/API unit cost discipline.",
            "Monitor monthly churn cohorts and payback period before scaling paid acquisition.",
        ],
        "Manufacturing": [
            "Oversee machinery procurement, vendor raw-material contracts, and quality control standards.",
            "Manage factory labour scheduling, safety compliance, and inventory working capital.",
            "Build regional distributor/B2B buyer relationships to maintain plant utilization.",
        ],
        "Marketplace": [
            "Solve cold-start liquidity by onboarding initial supply (sellers) in one focused geography.",
            "Maintain trust, dispute resolution, and payment settlement reliability between sides.",
            "Track take-rate net of buyer/seller acquisition subsidies.",
        ],
        "Service-based": [
            "Establish standardized service delivery SOPs and quality assurance across staff.",
            "Balance billable utilization rates with sales pipeline generation.",
            "Manage client retention and timely invoicing to protect monthly cash flow.",
        ],
    }

    return {
        "overall_score": overall_score,
        "overall_status": overall_status,
        "verdict": verdict,
        "confidence_level": confidence,
        "evidence_quality_pct": evidence_quality_pct,
        "evaluated_pillars_count": len(evaluated_pillars),
        "total_pillars_count": len(pillars),
        "pillars": pillars,
        "positive_factors": list(dict.fromkeys(all_positives)),
        "negative_factors": list(dict.fromkeys(all_negatives)),
        "missing_information": list(dict.fromkeys(all_missing)),
        "warnings": list(dict.fromkeys(warnings)),
        "recommended_actions": list(dict.fromkeys(recommended_actions)),
        "entrepreneur_responsibilities": responsibilities_by_model.get(
            inputs.business_model,
            [
                "Validate core pricing and unit margins with early paying customers.",
                "Track monthly cash burn, customer acquisition cost, and supplier reliability.",
                "Maintain GST, statutory registration, and financial bookkeeping from Day 1.",
            ],
        ),
    }

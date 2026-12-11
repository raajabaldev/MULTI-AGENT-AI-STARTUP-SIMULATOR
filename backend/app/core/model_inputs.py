"""Normalized input extraction & explicit assumptions register from stored startup evaluations."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class NormalizedStartupInputs:
    business_model: str
    business_type: str
    offering_type: str
    available_capital_inr: float | None

    # Normalized core economic & financial drivers (None if missing/unknown)
    unit_label: str
    selling_price_per_unit_inr: float | None = None
    variable_cost_per_unit_inr: float | None = None
    monthly_volume_units: float | None = None
    monthly_fixed_cost_inr: float | None = None
    monthly_marketing_budget_inr: float | None = None
    upfront_capex_inr: float | None = None

    # Model-specific drivers
    monthly_new_customers: float | None = None
    monthly_churn_pct: float | None = None
    client_retention_months: float | None = None
    repeat_orders: float | None = None
    production_capacity: float | None = None
    workers_count: float | None = None
    commission_pct: float | None = None
    avg_transaction_value_inr: float | None = None

    # Qualitative/readiness inputs
    estimated_tam_inr: float | None = None
    competitor_count: float | None = None
    differentiation_strength: float | None = None
    founder_experience_years: float | None = None
    technical_readiness: float | None = None
    regulatory_complexity: float | None = None

    # Transparency & provenance tracking
    missing_inputs: list[str] = field(default_factory=list)
    unknown_inputs: list[str] = field(default_factory=list)
    assumptions_register: list[dict[str, Any]] = field(default_factory=list)
    cost_breakdown_items: list[dict[str, Any]] = field(default_factory=list)
    ledger_entries: list[dict[str, Any]] = field(default_factory=list)


def _read_num(
    answers: dict[str, Any],
    overrides: dict[str, Any],
    key: str,
    label: str,
    missing_list: list[str],
    unknown_list: list[str],
    assumptions: list[dict[str, Any]],
    ledger: list[dict[str, Any]],
    unit: str = "₹",
    required: bool = True,
) -> float | None:
    if key in overrides and overrides[key] is not None:
        val = float(overrides[key])
        assumptions.append(
            {
                "variable": key,
                "label": label,
                "value": val,
                "source": "user_override",
                "note": "Adjusted via interactive sensitivity controls.",
            }
        )
        ledger.append(
            {
                "variable_key": key,
                "label": label,
                "value_display": f"{val:,.2f}".rstrip("0").rstrip("."),
                "numeric_value": val,
                "unit": unit,
                "info_status": "USER-PROVIDED",
                "method": "Interactive sensitivity override",
                "source_name": "User Override",
                "key_assumptions": "Sensitivity simulation test value.",
                "confidence": "Medium",
            }
        )
        return val

    entry = answers.get(key)
    if not isinstance(entry, dict):
        if required:
            missing_list.append(label)
        return None
    if entry.get("is_unknown") or entry.get("status") == "UNKNOWN":
        unknown_list.append(label)
        if required:
            missing_list.append(f"{label} (marked unknown)")
        ledger.append(
            {
                "variable_key": key,
                "label": label,
                "value_display": "Unknown",
                "numeric_value": None,
                "unit": unit,
                "info_status": "UNKNOWN",
                "method": "Marked unknown by user",
                "source_name": "",
                "key_assumptions": "Insufficient information available.",
                "confidence": "Insufficient",
            }
        )
        return None
    raw = entry.get("value")
    if raw is None or raw == "":
        if required:
            missing_list.append(label)
        return None
    try:
        num = float(raw)
    except (TypeError, ValueError):
        if required:
            missing_list.append(label)
        return None

    info_status = entry.get("status") or "USER-PROVIDED"
    if info_status == "AI-ESTIMATED":
        assumptions.append(
            {
                "variable": key,
                "label": label,
                "value": num,
                "source": "AI-ESTIMATED",
                "note": entry.get("note") or "Preliminary AI benchmark estimate requested during discovery.",
            }
        )
    ledger.append(
        {
            "variable_key": key,
            "label": label,
            "value_display": f"{num:,.2f}".rstrip("0").rstrip("."),
            "numeric_value": num,
            "unit": unit,
            "info_status": info_status,
            "method": "Benchmark estimation" if info_status == "AI-ESTIMATED" else "Direct user input",
            "source_name": entry.get("source_name") or ("VentureBoard Discovery Estimator" if info_status == "AI-ESTIMATED" else "Founder Input"),
            "key_assumptions": entry.get("note") or ("Preliminary benchmark pending real quotes." if info_status == "AI-ESTIMATED" else "Provided directly by founder."),
            "confidence": "Low" if info_status == "AI-ESTIMATED" else "High",
        }
    )
    return num


def extract_normalized_inputs(
    startup: Any,
    overrides: dict[str, Any] | None = None,
) -> NormalizedStartupInputs:
    """Map model-specific questionnaire answers into normalized economic/financial inputs."""
    answers: dict[str, Any] = startup.questionnaire_answers or {}
    ov: dict[str, Any] = overrides or {}

    missing: list[str] = []
    unknown: list[str] = []
    assumptions: list[dict[str, Any]] = []
    cost_items: list[dict[str, Any]] = []
    ledger: list[dict[str, Any]] = []

    classification = getattr(startup, "classification", None)
    model = (
        classification.primary_engine_model
        if classification is not None and getattr(classification, "primary_engine_model", None)
        else startup.business_model
    )
    available_cap = (
        float(ov["available_capital_inr"])
        if ov.get("available_capital_inr") is not None
        else startup.available_capital_inr
    )
    if available_cap is None:
        missing.append("Available startup capital (₹)")
    else:
        ledger.append(
            {
                "variable_key": "available_capital_inr",
                "label": "Available Startup Capital",
                "value_display": f"₹{available_cap:,.0f}",
                "numeric_value": available_cap,
                "unit": "₹",
                "info_status": "USER-PROVIDED",
                "method": "Initial discovery budget",
                "source_name": "Founder Input",
                "key_assumptions": "Stated starting budget.",
                "confidence": "High",
            }
        )

    norm = NormalizedStartupInputs(
        business_model=model,
        business_type=startup.business_type,
        offering_type=startup.offering_type,
        available_capital_inr=available_cap,
        unit_label="unit",
        missing_inputs=missing,
        unknown_inputs=unknown,
        assumptions_register=assumptions,
        cost_breakdown_items=cost_items,
        ledger_entries=ledger,
    )

    if model in ("SaaS", "Subscription", "Licensing"):
        norm.unit_label = "subscriber-month"
        norm.selling_price_per_unit_inr = _read_num(
            answers, ov, "subscription_price_inr", "Subscription price per month (₹)", missing, unknown, assumptions, ledger
        )
        norm.monthly_volume_units = _read_num(
            answers, ov, "expected_customers", "Expected paying customers", missing, unknown, assumptions, ledger
        )
        norm.monthly_new_customers = _read_num(
            answers, ov, "monthly_new_customers", "Monthly new customers", missing, unknown, assumptions, ledger
        )
        norm.monthly_churn_pct = _read_num(
            answers, ov, "monthly_churn_pct", "Monthly churn rate (%)", missing, unknown, assumptions, ledger
        )
        hosting = _read_num(
            answers, ov, "hosting_cost_monthly_inr", "Monthly hosting & API cost (₹)", missing, unknown, assumptions, ledger
        )
        dev_cost = _read_num(
            answers, ov, "development_cost_upfront_inr", "Upfront development cost (₹)", missing, unknown, assumptions, ledger
        )
        marketing = _read_num(
            answers, ov, "monthly_marketing_budget_inr", "Monthly marketing budget (₹)", missing, unknown, assumptions, ledger
        )
        opex = _read_num(
            answers, ov, "monthly_operating_expenses_inr", "Monthly fixed operating expenses (₹)", missing, unknown, assumptions, ledger
        )

        norm.upfront_capex_inr = dev_cost
        norm.monthly_marketing_budget_inr = marketing

        if opex is not None or marketing is not None:
            norm.monthly_fixed_cost_inr = (opex or 0.0) + (marketing or 0.0)
            if opex is None or marketing is None:
                assumptions.append(
                    {
                        "variable": "monthly_fixed_cost_inr",
                        "label": "Monthly fixed cost partial sum",
                        "value": norm.monthly_fixed_cost_inr,
                        "source": "calculated",
                        "note": "Summed available fixed overhead components; missing component excluded.",
                    }
                )

        if hosting is not None and norm.monthly_volume_units is not None and norm.monthly_volume_units > 0:
            norm.variable_cost_per_unit_inr = round(hosting / norm.monthly_volume_units, 2)
            assumptions.append(
                {
                    "variable": "variable_cost_per_unit_inr",
                    "label": "Variable hosting/API cost per customer",
                    "value": norm.variable_cost_per_unit_inr,
                    "source": "calculated",
                    "note": "Derived by dividing monthly hosting & API cost by expected paying customers.",
                }
            )
        elif hosting is not None:
            norm.variable_cost_per_unit_inr = 0.0

        if opex:
            cost_items.append({"category": "Fixed OpEx & Payroll", "monthly_amount": opex})
        if marketing:
            cost_items.append({"category": "Marketing & Acquisition", "monthly_amount": marketing})
        if hosting:
            cost_items.append({"category": "Cloud Hosting & APIs", "monthly_amount": hosting})

    elif model == "Manufacturing":
        norm.unit_label = "unit"
        norm.selling_price_per_unit_inr = _read_num(
            answers, ov, "selling_price_per_unit_inr", "Selling price per unit (₹)", missing, unknown, assumptions, ledger
        )
        norm.monthly_volume_units = _read_num(
            answers, ov, "expected_monthly_production", "Expected monthly production (units)", missing, unknown, assumptions, ledger
        )
        norm.production_capacity = _read_num(
            answers, ov, "production_capacity", "Maximum monthly production capacity (units)", missing, unknown, assumptions, ledger
        )
        machinery = _read_num(
            answers, ov, "machinery_investment_inr", "Machinery & plant investment (₹)", missing, unknown, assumptions, ledger
        )
        raw_mat = _read_num(
            answers, ov, "raw_material_cost_per_unit_inr", "Raw material cost per unit (₹)", missing, unknown, assumptions, ledger
        )
        dist_cost = _read_num(
            answers, ov, "distribution_cost_per_unit_inr", "Distribution cost per unit (₹)", missing, unknown, assumptions, ledger
        )
        labour = _read_num(
            answers, ov, "labour_cost_monthly_inr", "Monthly labour cost (₹)", missing, unknown, assumptions, ledger
        )
        opex = _read_num(
            answers, ov, "monthly_operating_expenses_inr", "Monthly fixed factory overhead (₹)", missing, unknown, assumptions, ledger
        )
        marketing = _read_num(
            answers, ov, "monthly_marketing_budget_inr", "Monthly sales & marketing budget (₹)", missing, unknown, assumptions, ledger
        )
        norm.workers_count = _read_num(
            answers, ov, "workers_count", "Production workers", missing, unknown, assumptions, ledger, required=False
        )

        norm.upfront_capex_inr = machinery
        norm.monthly_marketing_budget_inr = marketing

        if raw_mat is not None or dist_cost is not None:
            norm.variable_cost_per_unit_inr = (raw_mat or 0.0) + (dist_cost or 0.0)

        if opex is not None or labour is not None or marketing is not None:
            norm.monthly_fixed_cost_inr = (opex or 0.0) + (labour or 0.0) + (marketing or 0.0)

        vol = norm.monthly_volume_units or 0.0
        if raw_mat and vol:
            cost_items.append({"category": "Raw Materials", "monthly_amount": raw_mat * vol})
        if dist_cost and vol:
            cost_items.append({"category": "Distribution & Logistics", "monthly_amount": dist_cost * vol})
        if labour:
            cost_items.append({"category": "Production Labour", "monthly_amount": labour})
        if opex:
            cost_items.append({"category": "Factory Overhead", "monthly_amount": opex})
        if marketing:
            cost_items.append({"category": "Sales & Marketing", "monthly_amount": marketing})

    elif model == "Marketplace":
        norm.unit_label = "transaction"
        aov = _read_num(
            answers, ov, "avg_transaction_value_inr", "Average transaction value (₹)", missing, unknown, assumptions, ledger
        )
        comm_pct = _read_num(
            answers, ov, "commission_pct", "Commission percentage (%)", missing, unknown, assumptions, ledger
        )
        txns = _read_num(
            answers, ov, "monthly_transactions", "Monthly transaction volume", missing, unknown, assumptions, ledger
        )
        gw_pct = _read_num(
            answers, ov, "payment_gateway_fee_pct", "Payment gateway/ops fee (%)", missing, unknown, assumptions, ledger
        )
        dev_cost = _read_num(
            answers, ov, "development_cost_upfront_inr", "Upfront platform build cost (₹)", missing, unknown, assumptions, ledger
        )
        marketing = _read_num(
            answers, ov, "monthly_marketing_budget_inr", "Monthly acquisition budget (₹)", missing, unknown, assumptions, ledger
        )
        opex = _read_num(
            answers, ov, "monthly_operating_expenses_inr", "Monthly fixed operating expenses (₹)", missing, unknown, assumptions, ledger
        )
        buyers = _read_num(
            answers, ov, "active_buyers_count", "Active monthly buyers", missing, unknown, assumptions, ledger, required=False
        )

        norm.avg_transaction_value_inr = aov
        norm.commission_pct = comm_pct
        norm.monthly_volume_units = txns
        norm.upfront_capex_inr = dev_cost
        norm.monthly_marketing_budget_inr = marketing

        if aov is not None and comm_pct is not None:
            norm.selling_price_per_unit_inr = round(aov * (comm_pct / 100.0), 2)
            assumptions.append(
                {
                    "variable": "net_revenue_per_transaction_inr",
                    "label": "Platform net revenue per transaction",
                    "value": norm.selling_price_per_unit_inr,
                    "source": "calculated",
                    "note": "Average Transaction Value × Commission %.",
                }
            )
        if aov is not None and gw_pct is not None:
            norm.variable_cost_per_unit_inr = round(aov * (gw_pct / 100.0), 2)
        if opex is not None or marketing is not None:
            norm.monthly_fixed_cost_inr = (opex or 0.0) + (marketing or 0.0)
        if buyers and txns and buyers > 0:
            norm.repeat_orders = round(txns / buyers, 2)

        if opex:
            cost_items.append({"category": "Platform Operations & Hosting", "monthly_amount": opex})
        if marketing:
            cost_items.append({"category": "Buyer/Seller Acquisition", "monthly_amount": marketing})
        if norm.variable_cost_per_unit_inr and txns:
            cost_items.append(
                {
                    "category": "Payment Processing & Transaction Ops",
                    "monthly_amount": norm.variable_cost_per_unit_inr * txns,
                }
            )

    elif model == "Service-based":
        norm.unit_label = "client engagement"
        norm.selling_price_per_unit_inr = _read_num(
            answers, ov, "service_price_inr", "Price per service (₹)", missing, unknown, assumptions, ledger
        )
        norm.monthly_volume_units = _read_num(
            answers, ov, "monthly_clients", "Monthly clients", missing, unknown, assumptions, ledger
        )
        norm.variable_cost_per_unit_inr = _read_num(
            answers, ov, "cost_per_service_inr", "Direct cost per service (₹)", missing, unknown, assumptions, ledger
        )
        payroll = _read_num(
            answers, ov, "monthly_payroll_inr", "Monthly staff payroll (₹)", missing, unknown, assumptions, ledger
        )
        opex = _read_num(
            answers, ov, "monthly_operating_expenses_inr", "Monthly fixed overhead (₹)", missing, unknown, assumptions, ledger
        )
        marketing = _read_num(
            answers, ov, "monthly_marketing_budget_inr", "Monthly marketing budget (₹)", missing, unknown, assumptions, ledger
        )
        norm.client_retention_months = _read_num(
            answers, ov, "client_retention_months", "Client retention (months)", missing, unknown, assumptions, ledger
        )
        norm.workers_count = _read_num(
            answers, ov, "employee_count", "Delivery staff count", missing, unknown, assumptions, ledger, required=False
        )

        norm.upfront_capex_inr = 0.0
        norm.monthly_marketing_budget_inr = marketing
        if payroll is not None or opex is not None or marketing is not None:
            norm.monthly_fixed_cost_inr = (payroll or 0.0) + (opex or 0.0) + (marketing or 0.0)

        vol = norm.monthly_volume_units or 0.0
        if norm.variable_cost_per_unit_inr and vol:
            cost_items.append(
                {
                    "category": "Direct Service Delivery",
                    "monthly_amount": norm.variable_cost_per_unit_inr * vol,
                }
            )
        if payroll:
            cost_items.append({"category": "Staff Payroll", "monthly_amount": payroll})
        if opex:
            cost_items.append({"category": "Office & Overhead", "monthly_amount": opex})
        if marketing:
            cost_items.append({"category": "Client Acquisition", "monthly_amount": marketing})

    else:
        norm.unit_label = "order/unit"
        norm.selling_price_per_unit_inr = _read_num(
            answers, ov, "selling_price_per_unit_inr", "Selling price / AOV (₹)", missing, unknown, assumptions, ledger
        )
        norm.monthly_volume_units = _read_num(
            answers, ov, "expected_monthly_units", "Expected monthly volume", missing, unknown, assumptions, ledger
        )
        norm.variable_cost_per_unit_inr = _read_num(
            answers, ov, "variable_cost_per_unit_inr", "Variable cost per unit (₹)", missing, unknown, assumptions, ledger
        )
        norm.upfront_capex_inr = _read_num(
            answers, ov, "upfront_setup_cost_inr", "Upfront setup cost (₹)", missing, unknown, assumptions, ledger
        )
        opex = _read_num(
            answers, ov, "monthly_operating_expenses_inr", "Monthly fixed expenses (₹)", missing, unknown, assumptions, ledger
        )
        marketing = _read_num(
            answers, ov, "monthly_marketing_budget_inr", "Monthly marketing budget (₹)", missing, unknown, assumptions, ledger
        )
        norm.repeat_orders = _read_num(
            answers, ov, "repeat_orders_per_customer", "Lifetime repeat orders per customer", missing, unknown, assumptions, ledger
        )

        norm.monthly_marketing_budget_inr = marketing
        if opex is not None or marketing is not None:
            norm.monthly_fixed_cost_inr = (opex or 0.0) + (marketing or 0.0)

        vol = norm.monthly_volume_units or 0.0
        if norm.variable_cost_per_unit_inr and vol:
            cost_items.append(
                {"category": "COGS & Fulfillment", "monthly_amount": norm.variable_cost_per_unit_inr * vol}
            )
        if opex:
            cost_items.append({"category": "Fixed Operating Expenses", "monthly_amount": opex})
        if marketing:
            cost_items.append({"category": "Marketing & Acquisition", "monthly_amount": marketing})

    # Qualitative readiness fields (optional)
    norm.estimated_tam_inr = _read_num(
        answers, ov, "estimated_tam_inr", "Estimated target market size (₹)", missing, unknown, assumptions, ledger, required=False
    )
    norm.competitor_count = _read_num(
        answers, ov, "competitor_count", "Direct competitor count", missing, unknown, assumptions, ledger, required=False
    )
    norm.differentiation_strength = _read_num(
        answers, ov, "differentiation_strength", "Differentiation strength", missing, unknown, assumptions, ledger, required=False
    )
    norm.founder_experience_years = _read_num(
        answers, ov, "founder_domain_experience_years", "Founder experience (years)", missing, unknown, assumptions, ledger, required=False
    )
    norm.technical_readiness = _read_num(
        answers, ov, "technical_readiness", "Technical readiness (1-5)", missing, unknown, assumptions, ledger, required=False
    )
    norm.regulatory_complexity = _read_num(
        answers, ov, "regulatory_complexity", "Regulatory complexity (1-5)", missing, unknown, assumptions, ledger, required=False
    )

    # Apply generic sensitivity overrides if supplied (e.g. from Financial Analysis / Scenario Simulator)
    if ov.get("selling_price_per_unit_inr") is not None:
        norm.selling_price_per_unit_inr = float(ov["selling_price_per_unit_inr"])
    if ov.get("monthly_volume_units") is not None:
        norm.monthly_volume_units = float(ov["monthly_volume_units"])
    if ov.get("variable_cost_per_unit_inr") is not None:
        norm.variable_cost_per_unit_inr = float(ov["variable_cost_per_unit_inr"])
    if ov.get("monthly_fixed_cost_inr") is not None:
        norm.monthly_fixed_cost_inr = float(ov["monthly_fixed_cost_inr"])
    if ov.get("monthly_marketing_budget_inr") is not None:
        norm.monthly_marketing_budget_inr = float(ov["monthly_marketing_budget_inr"])
    if ov.get("monthly_churn_pct") is not None:
        norm.monthly_churn_pct = float(ov["monthly_churn_pct"])

    return norm

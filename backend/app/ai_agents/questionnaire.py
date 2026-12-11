"""Adaptive business-model questionnaire, validation, and classification helpers."""

from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any


BUSINESS_TYPES = [
    {
        "value": "B2B",
        "label": "B2B (Business-to-Business)",
        "description": "You sell products, software, or services primarily to other companies or organizations.",
    },
    {
        "value": "B2C",
        "label": "B2C (Business-to-Consumer)",
        "description": "You sell directly to individual retail consumers or households.",
    },
    {
        "value": "B2B2C",
        "label": "B2B2C (Business-to-Business-to-Consumer)",
        "description": "You partner with businesses (clinics, schools, stores) to reach end consumers.",
    },
    {
        "value": "C2C",
        "label": "C2C (Consumer-to-Consumer)",
        "description": "Individuals buy, sell, or trade directly with other individuals on your platform.",
    },
]

BUSINESS_MODELS = [
    {
        "value": "SaaS",
        "label": "SaaS (Software as a Service)",
        "description": "Cloud software sold via recurring monthly or annual subscriptions.",
    },
    {
        "value": "Manufacturing",
        "label": "Manufacturing",
        "description": "Producing physical goods using machinery, raw materials, and factory labour.",
    },
    {
        "value": "Marketplace",
        "label": "Marketplace",
        "description": "Connecting buyers and sellers and earning a commission or platform fee per transaction.",
    },
    {
        "value": "E-commerce",
        "label": "E-commerce",
        "description": "Selling physical or digital inventory directly to customers online.",
    },
    {
        "value": "Subscription",
        "label": "Subscription",
        "description": "Recurring delivery of curated goods, media, or membership access.",
    },
    {
        "value": "Service-based",
        "label": "Service-based",
        "description": "Consulting, agency, repair, healthcare, or skilled human service billed per project or retainer.",
    },
    {
        "value": "Licensing",
        "label": "Licensing",
        "description": "Charging royalties or fees to use your IP, brand, software, or technology.",
    },
    {
        "value": "Advertising",
        "label": "Advertising",
        "description": "Offering free content or tools and monetizing audience attention via ad placements.",
    },
    {
        "value": "Transaction-based",
        "label": "Transaction-based",
        "description": "Charging a flat or percentage fee each time a payment, booking, or transfer occurs.",
    },
    {
        "value": "Other",
        "label": "Other",
        "description": "Custom or hybrid revenue structure.",
    },
]


def suggest_classification(
    business_idea: str,
    target_customer_segment: str,
    offering_type: str,
) -> dict[str, Any]:
    """Provide sensible plain-English business type and model suggestions from idea text."""
    text = f"{business_idea} {target_customer_segment} {offering_type}".lower()

    # Business type suggestion
    if any(k in text for k in ("peer", "freelancer", "individual sellers", "second-hand", "c2c")):
        suggested_type = "C2C"
        type_reason = "Mentioned individual peers or direct consumer-to-consumer exchange."
    elif any(k in text for k in ("clinic", "retailer", "partner", "school", "restaurant", "dealer")) and any(
        k in text for k in ("consumer", "patient", "student", "customer", "diners")
    ):
        suggested_type = "B2B2C"
        type_reason = "Serves partner businesses that in turn serve end consumers."
    elif any(
        k in text
        for k in (
            "enterprise",
            "sme",
            "company",
            "companies",
            "business",
            "b2b",
            "warehouse",
            "hospital",
            "kirana",
            "merchant",
            "factory",
            "office",
        )
    ):
        suggested_type = "B2B"
        type_reason = "Target audience primarily consists of businesses or institutional buyers."
    else:
        suggested_type = "B2C"
        type_reason = "Appears oriented toward individual consumers."

    # Business model suggestion
    if any(k in text for k in ("factory", "manufactur", "plant", "machinery", "packaging", "hardware", "fabricat")):
        suggested_model = "Manufacturing"
        model_reason = "Involves physical production, machinery, or raw material conversion."
    elif any(k in text for k in ("marketplace", "commission", "buyers and sellers", "two-sided", "aggregator")):
        suggested_model = "Marketplace"
        model_reason = "Matches two sides of a market and monetizes via commission/take rate."
    elif any(k in text for k in ("saas", "software", "cloud", "dashboard", "api", "app subscription")):
        suggested_model = "SaaS"
        model_reason = "Software/cloud solution typically delivered on recurring subscriptions."
    elif any(k in text for k in ("ecommerce", "e-commerce", "d2c", "online store", "shopify", "retail store")):
        suggested_model = "E-commerce"
        model_reason = "Direct online sale of physical inventory to customers."
    elif any(k in text for k in ("agency", "consult", "repair", "salon", "coaching", "tutoring", "clinic", "service")):
        suggested_model = "Service-based"
        model_reason = "Revenue comes from delivering skilled services or client engagements."
    elif any(k in text for k in ("subscription", "membership", "box", "newsletter")):
        suggested_model = "Subscription"
        model_reason = "Recurring membership or subscription billing model."
    elif any(k in text for k in ("license", "licensing", "royalty", "patent")):
        suggested_model = "Licensing"
        model_reason = "Monetizes intellectual property via licensing agreements."
    elif any(k in text for k in ("ad ", "ads", "advertising", "sponsored", "media")):
        suggested_model = "Advertising"
        model_reason = "Monetizes user traffic or impressions through advertising."
    elif any(k in text for k in ("payment", "fintech", "booking fee", "remittance", "brokerage")):
        suggested_model = "Transaction-based"
        model_reason = "Charges a fee per completed transaction."
    elif offering_type.lower() == "service":
        suggested_model = "Service-based"
        model_reason = "Matches your selection of a service offering."
    else:
        suggested_model = "SaaS" if offering_type.lower() == "hybrid" else "E-commerce"
        model_reason = "Suggested default based on your offering type; adjust if needed."

    return {
        "suggested_business_type": suggested_type,
        "business_type_reason": type_reason,
        "suggested_business_model": suggested_model,
        "business_model_reason": model_reason,
    }


@dataclass
class QuestionSpec:
    id: str
    section: str
    label: str
    input_type: str  # currency_inr | number | percentage | boolean | select
    unit: str
    explanation: str
    required_for_core_math: bool = True
    allow_unknown: bool = True
    min_value: float | None = 0.0
    max_value: float | None = None
    options: list[str] | None = None
    depends_on: dict[str, Any] | None = None
    placeholder: str = ""


def _common_readiness_questions() -> list[QuestionSpec]:
    return [
        QuestionSpec(
            id="estimated_tam_inr",
            section="Market & Competition Context",
            label="Estimated annual target market size in India / target region (optional)",
            input_type="currency_inr",
            unit="₹/year",
            explanation="Total annual spending by your target customer segment in your target geography. Mark Unknown if you haven't researched it yet.",
            required_for_core_math=False,
            min_value=0.0,
            placeholder="e.g. 500000000",
        ),
        QuestionSpec(
            id="competitor_count",
            section="Market & Competition Context",
            label="Number of direct competitors in your target market",
            input_type="number",
            unit="competitors",
            explanation="Count established businesses solving the exact same problem in your target city or region.",
            required_for_core_math=False,
            min_value=0.0,
            max_value=500.0,
            placeholder="e.g. 5",
        ),
        QuestionSpec(
            id="differentiation_strength",
            section="Market & Competition Context",
            label="Product/service differentiation strength (1 = commodity, 5 = strong moat)",
            input_type="select",
            unit="score (1-5)",
            explanation="Rate how unique your offering is compared to existing alternatives in price, quality, speed, or IP.",
            required_for_core_math=False,
            min_value=1.0,
            max_value=5.0,
            options=["1", "2", "3", "4", "5"],
        ),
        QuestionSpec(
            id="founder_domain_experience_years",
            section="Team & Technical Readiness",
            label="Founder / team relevant industry experience",
            input_type="number",
            unit="years",
            explanation="Combined years of practical experience in this industry or closely related operations.",
            required_for_core_math=False,
            min_value=0.0,
            max_value=50.0,
            placeholder="e.g. 3",
        ),
        QuestionSpec(
            id="technical_readiness",
            section="Team & Technical Readiness",
            label="Technical / production readiness (1 = concept only, 5 = working prototype/facility)",
            input_type="select",
            unit="score (1-5)",
            explanation="How close is your core product, software, or production workflow to being ready for paying customers?",
            required_for_core_math=False,
            min_value=1.0,
            max_value=5.0,
            options=["1", "2", "3", "4", "5"],
        ),
        QuestionSpec(
            id="regulatory_complexity",
            section="Team & Technical Readiness",
            label="Regulatory / licensing complexity (1 = minimal, 5 = strict approvals required)",
            input_type="select",
            unit="score (1-5)",
            explanation="Reflects FSSAI, RBI, CDSCO, GST, environmental, or municipal permits needed before launch.",
            required_for_core_math=False,
            min_value=1.0,
            max_value=5.0,
            options=["1", "2", "3", "4", "5"],
        ),
    ]


def _model_questions(business_model: str) -> list[QuestionSpec]:
    if business_model in ("SaaS", "Subscription", "Licensing"):
        return [
            QuestionSpec(
                id="subscription_price_inr",
                section="Revenue & Pricing",
                label="Expected monthly price per customer / subscriber",
                input_type="currency_inr",
                unit="₹/month",
                explanation="Average monthly subscription or license fee a customer pays (for annual plans, divide by 12).",
                placeholder="e.g. 1999",
            ),
            QuestionSpec(
                id="expected_customers",
                section="Revenue & Pricing",
                label="Expected paying customers at steady Year 1 scale",
                input_type="number",
                unit="customers",
                explanation="Realistic number of active paying customers you aim to serve monthly during Year 1.",
                placeholder="e.g. 120",
            ),
            QuestionSpec(
                id="monthly_new_customers",
                section="Growth & Retention",
                label="Expected new customers acquired per month",
                input_type="number",
                unit="customers/month",
                explanation="How many net new paying accounts your sales/marketing channels can convert each month.",
                placeholder="e.g. 15",
            ),
            QuestionSpec(
                id="monthly_churn_pct",
                section="Growth & Retention",
                label="Expected monthly customer churn rate",
                input_type="percentage",
                unit="% / month",
                explanation="Percentage of subscribers who cancel each month (typical B2B SaaS: 2–5%, consumer: 5–12%).",
                min_value=0.0,
                max_value=100.0,
                placeholder="e.g. 4",
            ),
            QuestionSpec(
                id="development_cost_upfront_inr",
                section="Startup & Operating Costs",
                label="Upfront software / product development cost",
                input_type="currency_inr",
                unit="₹ (one-time)",
                explanation="Initial engineering, design, or setup expenditure required to launch v1.",
                placeholder="e.g. 350000",
            ),
            QuestionSpec(
                id="hosting_cost_monthly_inr",
                section="Startup & Operating Costs",
                label="Monthly cloud hosting, APIs & variable tech cost",
                input_type="currency_inr",
                unit="₹/month",
                explanation="Monthly server, database, payment gateway, and third-party API expenses.",
                placeholder="e.g. 18000",
            ),
            QuestionSpec(
                id="monthly_marketing_budget_inr",
                section="Startup & Operating Costs",
                label="Monthly marketing & customer acquisition budget",
                input_type="currency_inr",
                unit="₹/month",
                explanation="Monthly spend on digital ads, outbound sales, content, and promotions.",
                placeholder="e.g. 45000",
            ),
            QuestionSpec(
                id="monthly_operating_expenses_inr",
                section="Startup & Operating Costs",
                label="Other monthly fixed operating expenses (rent, admin, salaries)",
                input_type="currency_inr",
                unit="₹/month",
                explanation="Fixed monthly overhead independent of customer count.",
                placeholder="e.g. 85000",
            ),
            QuestionSpec(
                id="has_hired_team",
                section="Team Structure",
                label="Will you hire full-time employees at launch?",
                input_type="boolean",
                unit="Yes / No",
                explanation="Determines whether payroll overhead should be tracked separately.",
                required_for_core_math=False,
                allow_unknown=False,
            ),
            QuestionSpec(
                id="employee_count",
                section="Team Structure",
                label="Planned full-time employees at launch",
                input_type="number",
                unit="employees",
                explanation="Number of full-time team members on payroll.",
                required_for_core_math=False,
                depends_on={"question_id": "has_hired_team", "equals": True},
                placeholder="e.g. 3",
            ),
        ]

    if business_model == "Manufacturing":
        return [
            QuestionSpec(
                id="selling_price_per_unit_inr",
                section="Pricing & Production Volume",
                label="Selling price per unit",
                input_type="currency_inr",
                unit="₹/unit",
                explanation="Ex-factory or wholesale price charged per finished unit.",
                placeholder="e.g. 450",
            ),
            QuestionSpec(
                id="expected_monthly_production",
                section="Pricing & Production Volume",
                label="Expected monthly production & sales volume",
                input_type="number",
                unit="units/month",
                explanation="Number of units you realistically expect to produce and sell each month.",
                placeholder="e.g. 2000",
            ),
            QuestionSpec(
                id="production_capacity",
                section="Pricing & Production Volume",
                label="Maximum monthly production capacity",
                input_type="number",
                unit="units/month",
                explanation="Upper physical output limit of your planned machinery and shift schedule.",
                placeholder="e.g. 3500",
            ),
            QuestionSpec(
                id="machinery_investment_inr",
                section="Capital & Unit Costs",
                label="Machinery, tooling & plant setup investment",
                input_type="currency_inr",
                unit="₹ (one-time)",
                explanation="Upfront capital expenditure required for machines, moulds, and plant installation.",
                placeholder="e.g. 1200000",
            ),
            QuestionSpec(
                id="raw_material_cost_per_unit_inr",
                section="Capital & Unit Costs",
                label="Raw material cost per unit",
                input_type="currency_inr",
                unit="₹/unit",
                explanation="Direct material and packaging cost consumed per manufactured unit.",
                placeholder="e.g. 180",
            ),
            QuestionSpec(
                id="distribution_cost_per_unit_inr",
                section="Capital & Unit Costs",
                label="Logistics & distribution expense per unit",
                input_type="currency_inr",
                unit="₹/unit",
                explanation="Freight, warehousing, and last-mile delivery cost per unit.",
                placeholder="e.g. 35",
            ),
            QuestionSpec(
                id="labour_cost_monthly_inr",
                section="Operating Overhead",
                label="Monthly production labour cost",
                input_type="currency_inr",
                unit="₹/month",
                explanation="Total monthly wages for factory operators and supervisors.",
                placeholder="e.g. 120000",
            ),
            QuestionSpec(
                id="workers_count",
                section="Operating Overhead",
                label="Number of production workers",
                input_type="number",
                unit="workers",
                explanation="Used to compute Total Product, Average Product, and Marginal Product per worker.",
                required_for_core_math=False,
                min_value=1.0,
                placeholder="e.g. 8",
            ),
            QuestionSpec(
                id="monthly_operating_expenses_inr",
                section="Operating Overhead",
                label="Monthly fixed factory overhead (rent, electricity, maintenance)",
                input_type="currency_inr",
                unit="₹/month",
                explanation="Fixed monthly costs incurred regardless of output level.",
                placeholder="e.g. 95000",
            ),
            QuestionSpec(
                id="monthly_marketing_budget_inr",
                section="Operating Overhead",
                label="Monthly sales & dealer acquisition budget",
                input_type="currency_inr",
                unit="₹/month",
                explanation="Monthly spend on distributor outreach, trade shows, and marketing.",
                placeholder="e.g. 40000",
            ),
        ]

    if business_model == "Marketplace":
        return [
            QuestionSpec(
                id="avg_transaction_value_inr",
                section="Marketplace Volume & Take Rate",
                label="Average transaction value (order size)",
                input_type="currency_inr",
                unit="₹/transaction",
                explanation="Average Gross Merchandise Value (GMV) per completed order or booking.",
                placeholder="e.g. 2500",
            ),
            QuestionSpec(
                id="commission_pct",
                section="Marketplace Volume & Take Rate",
                label="Platform commission / take rate",
                input_type="percentage",
                unit="%",
                explanation="Percentage of each transaction retained as platform revenue.",
                min_value=0.1,
                max_value=100.0,
                placeholder="e.g. 12",
            ),
            QuestionSpec(
                id="monthly_transactions",
                section="Marketplace Volume & Take Rate",
                label="Expected monthly transaction volume",
                input_type="number",
                unit="transactions/month",
                explanation="Estimated completed orders per month once both buyer & seller sides are active.",
                placeholder="e.g. 600",
            ),
            QuestionSpec(
                id="active_sellers_count",
                section="Liquidity & Participants",
                label="Target active sellers / providers",
                input_type="number",
                unit="sellers",
                explanation="Number of verified suppliers or service providers listed on the marketplace.",
                placeholder="e.g. 75",
            ),
            QuestionSpec(
                id="active_buyers_count",
                section="Liquidity & Participants",
                label="Target active monthly buyers",
                input_type="number",
                unit="buyers",
                explanation="Unique paying buyers placing orders in a typical month.",
                placeholder="e.g. 450",
            ),
            QuestionSpec(
                id="payment_gateway_fee_pct",
                section="Costs & Acquisition",
                label="Variable payment gateway / support fee per transaction (% of GMV)",
                input_type="percentage",
                unit="%",
                explanation="Direct variable cost per transaction (typically 2%–3% in India for UPI/cards + ops).",
                min_value=0.0,
                max_value=50.0,
                placeholder="e.g. 2.2",
            ),
            QuestionSpec(
                id="development_cost_upfront_inr",
                section="Costs & Acquisition",
                label="Upfront marketplace platform development cost",
                input_type="currency_inr",
                unit="₹ (one-time)",
                explanation="Initial engineering and onboarding cost to build and launch the platform.",
                placeholder="e.g. 450000",
            ),
            QuestionSpec(
                id="monthly_marketing_budget_inr",
                section="Costs & Acquisition",
                label="Monthly buyer & seller acquisition budget",
                input_type="currency_inr",
                unit="₹/month",
                explanation="Monthly spend to grow both supply and demand sides.",
                placeholder="e.g. 75000",
            ),
            QuestionSpec(
                id="monthly_operating_expenses_inr",
                section="Costs & Acquisition",
                label="Monthly fixed operating & hosting expenses",
                input_type="currency_inr",
                unit="₹/month",
                explanation="Fixed monthly team, support, cloud, and compliance costs.",
                placeholder="e.g. 110000",
            ),
        ]

    if business_model == "Service-based":
        return [
            QuestionSpec(
                id="service_price_inr",
                section="Service Pricing & Demand",
                label="Average price per service / client engagement",
                input_type="currency_inr",
                unit="₹/service",
                explanation="Average billing per completed project, visit, or monthly retainer.",
                placeholder="e.g. 25000",
            ),
            QuestionSpec(
                id="monthly_clients",
                section="Service Pricing & Demand",
                label="Expected monthly clients / engagements",
                input_type="number",
                unit="clients/month",
                explanation="Number of billable client engagements delivered per month.",
                placeholder="e.g. 18",
            ),
            QuestionSpec(
                id="cost_per_service_inr",
                section="Delivery & Team Costs",
                label="Direct variable cost per service delivery",
                input_type="currency_inr",
                unit="₹/service",
                explanation="Direct consumables, contractor payout, or travel cost incurred per client job.",
                placeholder="e.g. 6500",
            ),
            QuestionSpec(
                id="employee_count",
                section="Delivery & Team Costs",
                label="Required delivery staff / employees",
                input_type="number",
                unit="employees",
                explanation="Number of salaried specialists or staff needed to fulfill monthly volume.",
                min_value=0.0,
                placeholder="e.g. 4",
            ),
            QuestionSpec(
                id="monthly_payroll_inr",
                section="Delivery & Team Costs",
                label="Monthly staff payroll expense",
                input_type="currency_inr",
                unit="₹/month",
                explanation="Total monthly salaries and benefits for delivery and support staff.",
                placeholder="e.g. 140000",
            ),
            QuestionSpec(
                id="monthly_operating_expenses_inr",
                section="Delivery & Team Costs",
                label="Monthly fixed overhead (office, tools, utilities)",
                input_type="currency_inr",
                unit="₹/month",
                explanation="Fixed monthly costs excluding variable delivery expenses.",
                placeholder="e.g. 55000",
            ),
            QuestionSpec(
                id="monthly_marketing_budget_inr",
                section="Acquisition & Retention",
                label="Monthly client acquisition / marketing budget",
                input_type="currency_inr",
                unit="₹/month",
                explanation="Monthly spend on lead generation, referrals, and local marketing.",
                placeholder="e.g. 25000",
            ),
            QuestionSpec(
                id="client_retention_months",
                section="Acquisition & Retention",
                label="Average client retention / repeat lifespan",
                input_type="number",
                unit="months",
                explanation="How many months or repeat cycles an average client stays with your business.",
                min_value=1.0,
                placeholder="e.g. 8",
            ),
        ]

    # E-commerce, Advertising, Transaction-based, Other
    return [
        QuestionSpec(
            id="selling_price_per_unit_inr",
            section="Unit Pricing & Demand",
            label="Average revenue per order / unit / transaction",
            input_type="currency_inr",
            unit="₹/unit",
            explanation="Average selling price (AOV) or revenue earned per unit/transaction.",
            placeholder="e.g. 1499",
        ),
        QuestionSpec(
            id="expected_monthly_units",
            section="Unit Pricing & Demand",
            label="Expected monthly sales volume (orders / units)",
            input_type="number",
            unit="units/month",
            explanation="Realistic monthly order or transaction count at initial steady run-rate.",
            placeholder="e.g. 400",
        ),
        QuestionSpec(
            id="variable_cost_per_unit_inr",
            section="Costs & Margin",
            label="Direct variable cost per unit (COGS, shipping, payment fees)",
            input_type="currency_inr",
            unit="₹/unit",
            explanation="All direct costs incurred to procure, pack, ship, and process each unit.",
            placeholder="e.g. 720",
        ),
        QuestionSpec(
            id="upfront_setup_cost_inr",
            section="Costs & Margin",
            label="Upfront setup, initial inventory & launch cost",
            input_type="currency_inr",
            unit="₹ (one-time)",
            explanation="Initial capital spent on website, initial stock, branding, or setup.",
            placeholder="e.g. 250000",
        ),
        QuestionSpec(
            id="monthly_operating_expenses_inr",
            section="Costs & Margin",
            label="Monthly fixed operating expenses (team, warehouse, software)",
            input_type="currency_inr",
            unit="₹/month",
            explanation="Fixed monthly costs independent of order volume.",
            placeholder="e.g. 70000",
        ),
        QuestionSpec(
            id="monthly_marketing_budget_inr",
            section="Acquisition & Retention",
            label="Monthly marketing & customer acquisition spend",
            input_type="currency_inr",
            unit="₹/month",
            explanation="Monthly budget allocated to ads, influencers, and promotions.",
            placeholder="e.g. 50000",
        ),
        QuestionSpec(
            id="repeat_orders_per_customer",
            section="Acquisition & Retention",
            label="Expected average orders per customer (lifetime)",
            input_type="number",
            unit="orders",
            explanation="Total orders an average customer places over their lifetime (e.g., 2.5).",
            min_value=1.0,
            placeholder="e.g. 2.5",
        ),
    ]


def get_adaptive_questions(
    business_model: str,
    existing_answers: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """Return active questions tailored to the business model and conditional dependencies."""
    answers = existing_answers or {}
    specs = _model_questions(business_model) + _common_readiness_questions()

    visible: list[dict[str, Any]] = []
    for q in specs:
        if q.depends_on:
            dep_id = q.depends_on["question_id"]
            expected = q.depends_on["equals"]
            dep_entry = answers.get(dep_id)
            dep_val = dep_entry.get("value") if isinstance(dep_entry, dict) else dep_entry
            if dep_val != expected:
                continue
        visible.append(asdict(q))
    return visible


def validate_and_summarize_answers(
    business_model: str,
    answers: dict[str, Any],
) -> dict[str, Any]:
    """Validate submitted answers, detect missing variables, and report completion metrics."""
    questions = get_adaptive_questions(business_model, answers)
    errors: list[dict[str, str]] = []
    warnings: list[str] = []
    missing_required: list[dict[str, str]] = []
    unknown_fields: list[dict[str, str]] = []
    answered_count = 0

    for q in questions:
        qid = q["id"]
        entry = answers.get(qid)
        if not isinstance(entry, dict):
            if q["required_for_core_math"]:
                missing_required.append({"id": qid, "label": q["label"], "unit": q["unit"]})
            continue

        is_unknown = bool(entry.get("is_unknown", False))
        val = entry.get("value")

        if is_unknown:
            unknown_fields.append({"id": qid, "label": q["label"], "unit": q["unit"]})
            continue

        if val is None or val == "":
            if q["required_for_core_math"]:
                missing_required.append({"id": qid, "label": q["label"], "unit": q["unit"]})
            continue

        # Validate numeric bounds
        if q["input_type"] in ("currency_inr", "number", "percentage"):
            try:
                num = float(val)
            except (TypeError, ValueError):
                errors.append({"id": qid, "message": f"{q['label']} must be a valid number."})
                continue

            if q["min_value"] is not None and num < q["min_value"]:
                errors.append(
                    {"id": qid, "message": f"{q['label']} cannot be less than {q['min_value']}."}
                )
                continue
            if q["max_value"] is not None and num > q["max_value"]:
                errors.append(
                    {"id": qid, "message": f"{q['label']} cannot exceed {q['max_value']}."}
                )
                continue

        answered_count += 1

    # Cross-field domain checks
    if business_model == "Manufacturing":
        prod = _get_num(answers, "expected_monthly_production")
        cap = _get_num(answers, "production_capacity")
        if prod is not None and cap is not None and cap > 0 and prod > cap:
            warnings.append(
                f"Expected monthly production ({int(prod):,} units) exceeds maximum capacity ({int(cap):,} units)."
            )

    total_questions = len(questions)
    required_questions = [q for q in questions if q["required_for_core_math"]]
    answered_required = sum(
        1
        for q in required_questions
        if isinstance(answers.get(q["id"]), dict)
        and not answers[q["id"]].get("is_unknown")
        and answers[q["id"]].get("value") not in (None, "")
    )
    completion_pct = (
        round((answered_count / total_questions) * 100, 1) if total_questions > 0 else 0.0
    )
    core_coverage_pct = (
        round((answered_required / len(required_questions)) * 100, 1)
        if required_questions
        else 100.0
    )

    return {
        "total_questions": total_questions,
        "answered_count": answered_count,
        "unknown_count": len(unknown_fields),
        "missing_required_count": len(missing_required),
        "completion_pct": completion_pct,
        "core_math_coverage_pct": core_coverage_pct,
        "missing_required": missing_required,
        "unknown_fields": unknown_fields,
        "validation_errors": errors,
        "warnings": warnings,
        "sufficient_for_full_assessment": len(missing_required) == 0 and len(unknown_fields) <= 2,
    }


def _get_num(answers: dict[str, Any], key: str) -> float | None:
    entry = answers.get(key)
    if not isinstance(entry, dict) or entry.get("is_unknown"):
        return None
    val = entry.get("value")
    if val is None or val == "":
        return None
    try:
        return float(val)
    except (TypeError, ValueError):
        return None

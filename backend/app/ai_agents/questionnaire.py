"""Stage-aware Business Discovery & Adaptive One-Question-At-A-Time Engine."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import re
from typing import Any


@dataclass
class QuestionSpec:
    id: str
    section: str
    label: str
    why_it_matters: str
    input_type: str  # currency_inr | number | percentage | boolean | select | text
    unit: str
    explanation: str
    priority_rank: int = 10
    quick_mode_include: bool = False
    required_for_core_math: bool = True
    allow_unknown: bool = True
    allow_research: bool = True
    allow_natural_language: bool = True
    min_value: float | None = 0.0
    max_value: float | None = None
    options: list[str] | None = None
    suggested_answers: list[str] | None = None
    depends_on: dict[str, Any] | None = None
    placeholder: str = ""


def parse_natural_language_answer(text: str | None, input_type: str) -> float | None:
    """Extract a numeric value from beginner natural-language responses like 'around ₹500' or '2.5 lakh'."""
    if not text or not isinstance(text, str):
        return None
    cleaned = text.strip().lower().replace(",", "")
    if not cleaned:
        return None

    lakh_m = re.search(r"(\d+(?:\.\d+)?)\s*(?:lakh|lac|lakhs|lacs)\b", cleaned)
    if lakh_m and input_type == "currency_inr":
        return float(lakh_m.group(1)) * 100_000.0

    crore_m = re.search(r"(\d+(?:\.\d+)?)\s*(?:crore|crores|cr)\b", cleaned)
    if crore_m and input_type == "currency_inr":
        return float(crore_m.group(1)) * 10_000_000.0

    k_m = re.search(r"(\d+(?:\.\d+)?)\s*k\b", cleaned)
    if k_m and input_type in ("currency_inr", "number"):
        return float(k_m.group(1)) * 1_000.0

    num_m = re.search(r"(-?\d+(?:\.\d+)?)", cleaned)
    if num_m:
        return float(num_m.group(1))
    return None


def _common_readiness_questions() -> list[QuestionSpec]:
    return [
        QuestionSpec(
            id="estimated_tam_inr",
            section="Market & Competition Context",
            label="What is the approximate annual market size in your target region?",
            why_it_matters="Shows whether the addressable market is large enough to support your revenue targets.",
            input_type="currency_inr",
            unit="₹/year",
            explanation="Total annual customer spending on this category in your target geography. Click 'Research this for me' or 'I don't know' if unsure.",
            priority_rank=8,
            quick_mode_include=False,
            required_for_core_math=False,
            suggested_answers=["₹10 crore", "₹50 crore", "₹200 crore"],
            placeholder="",
        ),
        QuestionSpec(
            id="competitor_count",
            section="Market & Competition Context",
            label="How many direct competitors currently serve your target market?",
            why_it_matters="Determines pricing power, customer acquisition difficulty, and differentiation requirements.",
            input_type="number",
            unit="competitors",
            explanation="Count active companies solving the same problem in your target city or online market.",
            priority_rank=9,
            quick_mode_include=False,
            required_for_core_math=False,
            min_value=0.0,
            max_value=500.0,
            suggested_answers=["0–2 (emerging niche)", "5 (moderate)", "15+ (crowded)"],
            placeholder="",
        ),
        QuestionSpec(
            id="differentiation_strength",
            section="Market & Competition Context",
            label="How strong is your differentiation compared to existing alternatives? (1–5)",
            why_it_matters="Higher differentiation lowers price-war risk and improves customer retention.",
            input_type="select",
            unit="score (1-5)",
            explanation="1 = almost identical to existing options, 5 = clear product, cost, or brand moat.",
            priority_rank=10,
            quick_mode_include=False,
            required_for_core_math=False,
            min_value=1.0,
            max_value=5.0,
            options=["1", "2", "3", "4", "5"],
        ),
        QuestionSpec(
            id="founder_domain_experience_years",
            section="Founder & Readiness",
            label="How many years of relevant industry or operational experience do you/your team have?",
            why_it_matters="Helps identify skill gaps early and guides Entrepreneur Advisor hiring recommendations.",
            input_type="number",
            unit="years",
            explanation="Combined years of relevant domain, product, or business experience.",
            priority_rank=11,
            quick_mode_include=False,
            required_for_core_math=False,
            min_value=0.0,
            max_value=50.0,
            suggested_answers=["0 years (first-time)", "2 years", "5+ years"],
            placeholder="",
        ),
        QuestionSpec(
            id="technical_readiness",
            section="Founder & Readiness",
            label="How ready is your product, software, or production workflow today? (1–5)",
            why_it_matters="Estimates time and capital needed before you can onboard paying customers.",
            input_type="select",
            unit="score (1-5)",
            explanation="1 = pure idea on paper, 3 = working prototype/samples, 5 = ready for full launch.",
            priority_rank=6,
            quick_mode_include=False,
            required_for_core_math=False,
            min_value=1.0,
            max_value=5.0,
            options=["1", "2", "3", "4", "5"],
        ),
        QuestionSpec(
            id="regulatory_complexity",
            section="Founder & Readiness",
            label="How complex are licences, compliance, or approvals for this business? (1–5)",
            why_it_matters="Regulatory approvals (FSSAI, CDSCO, RBI, GST, factory permits) affect launch timeline and legal costs.",
            input_type="select",
            unit="score (1-5)",
            explanation="1 = standard GST/business registration only, 5 = strict regulatory licensing required.",
            priority_rank=12,
            quick_mode_include=False,
            required_for_core_math=False,
            min_value=1.0,
            max_value=5.0,
            options=["1", "2", "3", "4", "5"],
        ),
    ]


def _questions_for_engine_family(
    primary_engine_model: str,
    startup_stage: str,
) -> list[QuestionSpec]:
    is_idea_or_research = startup_stage in ("Idea Stage", "Research Stage")

    if primary_engine_model in ("SaaS", "Subscription", "Licensing"):
        return [
            QuestionSpec(
                id="subscription_price_inr",
                section="Pricing & Customers",
                label="What monthly price do you plan to charge per customer?",
                why_it_matters="Pricing directly drives MRR/ARR, gross margin, and how many customers you need to break even.",
                input_type="currency_inr",
                unit="₹/month",
                explanation="Average monthly subscription fee per customer (if annual billing, divide by 12).",
                priority_rank=1,
                quick_mode_include=True,
                suggested_answers=["₹499/mo", "₹1,499/mo", "₹4,999/mo"],
            ),
            QuestionSpec(
                id="expected_customers",
                section="Pricing & Customers",
                label="How many paying customers do you aim to reach in Year 1?",
                why_it_matters="Determines projected revenue scale and whether infrastructure/support costs stay viable.",
                input_type="number",
                unit="customers",
                explanation="Realistic number of active paying accounts at steady Year 1 scale.",
                priority_rank=2,
                quick_mode_include=True,
                suggested_answers=["50 customers", "150 customers", "500 customers"],
            ),
            QuestionSpec(
                id="development_cost_upfront_inr",
                section="Startup & Operating Costs",
                label="How much upfront product/software build cost do you expect before launch?",
                why_it_matters="Sets initial CapEx requirements and determines how much starting budget remains for runway.",
                input_type="currency_inr",
                unit="₹ (one-time)",
                explanation="One-time engineering, UI/UX, and MVP build cost.",
                priority_rank=3,
                quick_mode_include=True,
                suggested_answers=["₹1.5 lakh", "₹4 lakh", "₹10 lakh"],
            ),
            QuestionSpec(
                id="monthly_operating_expenses_inr",
                section="Startup & Operating Costs",
                label="What are your expected monthly fixed operating expenses (team, tools, office)?",
                why_it_matters="Determines your monthly cash burn rate and break-even customer count.",
                input_type="currency_inr",
                unit="₹/month",
                explanation="Fixed monthly expenses independent of customer count.",
                priority_rank=4,
                quick_mode_include=True,
                suggested_answers=["₹50,000/mo", "₹1.2 lakh/mo", "₹3 lakh/mo"],
            ),
            QuestionSpec(
                id="monthly_marketing_budget_inr",
                section="Growth & Acquisition",
                label="How much do you expect to spend monthly on marketing and customer acquisition?",
                why_it_matters="Drives Customer Acquisition Cost (CAC) and early-stage cash burn.",
                input_type="currency_inr",
                unit="₹/month",
                explanation="Monthly budget for digital ads, content, outreach, and sales demos.",
                priority_rank=5,
                quick_mode_include=True,
                suggested_answers=["₹20,000/mo", "₹50,000/mo", "₹1.5 lakh/mo"],
            ),
            QuestionSpec(
                id="monthly_new_customers",
                section="Growth & Acquisition",
                label="How many new paying customers do you expect to acquire per month?",
                why_it_matters="Required alongside marketing spend to compute exact Customer Acquisition Cost (CAC).",
                input_type="number",
                unit="customers/month",
                explanation="Net new paying accounts converted per month.",
                priority_rank=6,
                quick_mode_include=not is_idea_or_research,
                suggested_answers=["10/month", "25/month", "60/month"],
            ),
            QuestionSpec(
                id="monthly_churn_pct",
                section="Growth & Acquisition",
                label="What monthly customer cancellation (churn) rate do you expect?",
                why_it_matters="Churn determines customer lifespan and Lifetime Value (LTV).",
                input_type="percentage",
                unit="% / month",
                explanation="Typical Indian B2B SaaS churn is 2%–5%/month; consumer subscriptions are 6%–12%.",
                priority_rank=7,
                quick_mode_include=False,
                min_value=0.0,
                max_value=100.0,
                suggested_answers=["3%", "5%", "8%"],
            ),
            QuestionSpec(
                id="hosting_cost_monthly_inr",
                section="Startup & Operating Costs",
                label="What is your expected monthly cloud hosting, database & AI/API cost?",
                why_it_matters="Establishes variable delivery cost per customer and SaaS gross margin.",
                input_type="currency_inr",
                unit="₹/month",
                explanation="Monthly AWS/GCP/Vercel, database, and third-party API spend.",
                priority_rank=7,
                quick_mode_include=False,
                suggested_answers=["₹10,000/mo", "₹25,000/mo", "₹60,000/mo"],
            ),
            QuestionSpec(
                id="has_hired_team",
                section="Team Structure",
                label="Will you hire full-time employees at launch?",
                why_it_matters="Clarifies fixed payroll commitments versus founder-led execution.",
                input_type="boolean",
                unit="Yes / No",
                explanation="Select Yes if you plan salaried hires in the first 6 months.",
                priority_rank=13,
                quick_mode_include=False,
                required_for_core_math=False,
                allow_unknown=False,
                allow_research=False,
            ),
            QuestionSpec(
                id="employee_count",
                section="Team Structure",
                label="How many full-time employees will be on payroll at launch?",
                why_it_matters="Helps estimate operational overhead and management responsibilities.",
                input_type="number",
                unit="employees",
                explanation="Initial salaried headcount.",
                priority_rank=14,
                quick_mode_include=False,
                required_for_core_math=False,
                depends_on={"question_id": "has_hired_team", "equals": True},
            ),
        ]

    if primary_engine_model == "D2C / E-commerce":
        return [
            QuestionSpec(
                id="sourcing_approach",
                section="Sourcing & Fulfilment",
                label="Will you manufacture products yourself or source from a third-party / contract manufacturer?",
                why_it_matters="For a D2C brand, contract/private-label sourcing dramatically lowers upfront CapEx compared to setting up your own factory.",
                input_type="select",
                unit="sourcing model",
                explanation="Choose how your products will be produced and packed before shipping to customers.",
                priority_rank=1,
                quick_mode_include=True,
                required_for_core_math=False,
                options=[
                    "Third-Party / Contract Manufacturing",
                    "Private Label / White Label",
                    "Own In-House Manufacturing",
                    "Wholesale / Supplier Sourcing",
                    "Undecided",
                ],
                suggested_answers=["Third-Party / Contract Manufacturing", "Private Label / White Label"],
            ),
            QuestionSpec(
                id="selling_price_per_unit_inr",
                section="Unit Economics & Pricing",
                label="What average selling price (or order value) do you plan per unit/order?",
                why_it_matters="Determines gross margin room to cover shipping, packaging, returns, and digital ad costs.",
                input_type="currency_inr",
                unit="₹/order",
                explanation="Expected average customer order value (AOV) or product MRP.",
                priority_rank=2,
                quick_mode_include=True,
                suggested_answers=["₹599", "₹1,199", "₹1,999"],
            ),
            QuestionSpec(
                id="variable_cost_per_unit_inr",
                section="Unit Economics & Pricing",
                label="What is the direct unit cost (product cost + packaging + shipping + payment fee)?",
                why_it_matters="D2C brands typically need 55%–70% gross margin to afford customer acquisition and returns.",
                input_type="currency_inr",
                unit="₹/order",
                explanation="Landed COGS per order including bottle/pack, courier shipping, and COD/payment charges.",
                priority_rank=3,
                quick_mode_include=True,
                suggested_answers=["₹220", "₹450", "₹800"],
            ),
            QuestionSpec(
                id="expected_monthly_units",
                section="Demand & Marketing",
                label="How many monthly orders do you target once your store is active?",
                why_it_matters="Determines whether monthly contribution profit covers fixed brand/team overhead.",
                input_type="number",
                unit="orders/month",
                explanation="Realistic monthly order volume in early steady operations.",
                priority_rank=4,
                quick_mode_include=True,
                suggested_answers=["200 orders/mo", "500 orders/mo", "1,200 orders/mo"],
            ),
            QuestionSpec(
                id="monthly_marketing_budget_inr",
                section="Demand & Marketing",
                label="What monthly budget do you plan for Instagram/Meta ads, influencers & marketplaces?",
                why_it_matters="Paid social/marketplace ads are usually the #1 expense driver for D2C consumer brands.",
                input_type="currency_inr",
                unit="₹/month",
                explanation="Monthly customer acquisition budget across Meta, Google, and creator marketing.",
                priority_rank=5,
                quick_mode_include=True,
                suggested_answers=["₹40,000/mo", "₹1 lakh/mo", "₹2.5 lakh/mo"],
            ),
            QuestionSpec(
                id="upfront_setup_cost_inr",
                section="Capital & Fixed Overhead",
                label="How much initial capital is needed for first inventory batch, formulations, branding & website?",
                why_it_matters="Establishes Day-1 working capital lock-up before inventory sells through.",
                input_type="currency_inr",
                unit="₹ (one-time)",
                explanation="Initial MOQ inventory batch + website + packaging design + testing/licences.",
                priority_rank=6,
                quick_mode_include=not is_idea_or_research,
                suggested_answers=["₹2.5 lakh", "₹6 lakh", "₹12 lakh"],
            ),
            QuestionSpec(
                id="monthly_operating_expenses_inr",
                section="Capital & Fixed Overhead",
                label="What are your fixed monthly operating costs (team, warehouse, Shopify/tools)?",
                why_it_matters="Sets fixed overhead in break-even and cash runway calculations.",
                input_type="currency_inr",
                unit="₹/month",
                explanation="Monthly fixed costs independent of order volume.",
                priority_rank=7,
                quick_mode_include=False,
                suggested_answers=["₹35,000/mo", "₹80,000/mo", "₹1.8 lakh/mo"],
            ),
            QuestionSpec(
                id="repeat_orders_per_customer",
                section="Retention & LTV",
                label="How many repeat orders do you expect from a typical customer over 12–18 months?",
                why_it_matters="D2C brands often lose money on order #1 and become profitable on repeat purchases.",
                input_type="number",
                unit="orders",
                explanation="Total orders per customer lifetime (e.g., 2.2 for consumables/skincare).",
                priority_rank=8,
                quick_mode_include=False,
                min_value=1.0,
                suggested_answers=["1.5 orders", "2.5 orders", "4 orders"],
            ),
        ]

    if primary_engine_model == "Manufacturing":
        return [
            QuestionSpec(
                id="machinery_investment_inr",
                section="Capital & Production Setup",
                label="What upfront machinery, moulds, and factory setup investment is required?",
                why_it_matters="Machinery CapEx is the largest capital barrier and drives payback horizon.",
                input_type="currency_inr",
                unit="₹ (one-time)",
                explanation="Total one-time expenditure on machines, plant setup, and tooling.",
                priority_rank=1,
                quick_mode_include=True,
                suggested_answers=["₹5 lakh", "₹15 lakh", "₹40 lakh"],
            ),
            QuestionSpec(
                id="selling_price_per_unit_inr",
                section="Unit Economics & Volume",
                label="What selling price per unit do you plan to charge?",
                why_it_matters="Sets unit revenue and gross contribution above raw material cost.",
                input_type="currency_inr",
                unit="₹/unit",
                explanation="Ex-factory or wholesale price per finished unit.",
                priority_rank=2,
                quick_mode_include=True,
                suggested_answers=["₹150/unit", "₹450/unit", "₹1,200/unit"],
            ),
            QuestionSpec(
                id="raw_material_cost_per_unit_inr",
                section="Unit Economics & Volume",
                label="What is the direct raw material & packaging cost per unit?",
                why_it_matters="Determines variable cost floor and contribution margin per unit.",
                input_type="currency_inr",
                unit="₹/unit",
                explanation="Direct materials consumed per manufactured unit.",
                priority_rank=3,
                quick_mode_include=True,
                suggested_answers=["₹60/unit", "₹180/unit", "₹500/unit"],
            ),
            QuestionSpec(
                id="expected_monthly_production",
                section="Unit Economics & Volume",
                label="How many units do you expect to produce and sell per month?",
                why_it_matters="Drives capacity utilization, average fixed cost, and monthly break-even.",
                input_type="number",
                unit="units/month",
                explanation="Expected monthly production & sales volume.",
                priority_rank=4,
                quick_mode_include=True,
                suggested_answers=["1,000 units/mo", "3,000 units/mo", "10,000 units/mo"],
            ),
            QuestionSpec(
                id="monthly_operating_expenses_inr",
                section="Operating Overhead",
                label="What are your monthly fixed factory expenses (rent, power, maintenance)?",
                why_it_matters="Determines fixed monthly burn even during low-utilization months.",
                input_type="currency_inr",
                unit="₹/month",
                explanation="Fixed monthly factory and administrative overhead.",
                priority_rank=5,
                quick_mode_include=True,
                suggested_answers=["₹60,000/mo", "₹1.2 lakh/mo", "₹3 lakh/mo"],
            ),
            QuestionSpec(
                id="production_capacity",
                section="Capital & Production Setup",
                label="What is your maximum monthly production capacity (units)?",
                why_it_matters="Flags capacity bottlenecks and overtime/outsourcing marginal cost spikes.",
                input_type="number",
                unit="units/month",
                explanation="Maximum monthly units achievable on planned machines.",
                priority_rank=6,
                quick_mode_include=False,
            ),
            QuestionSpec(
                id="distribution_cost_per_unit_inr",
                section="Unit Economics & Volume",
                label="What is the logistics & distribution cost per unit?",
                why_it_matters="Transport and freight materially reduce net contribution for physical goods.",
                input_type="currency_inr",
                unit="₹/unit",
                explanation="Freight and delivery expense per unit.",
                priority_rank=7,
                quick_mode_include=False,
            ),
            QuestionSpec(
                id="labour_cost_monthly_inr",
                section="Operating Overhead",
                label="What is your expected monthly factory labour wage bill?",
                why_it_matters="Adds to monthly fixed operating cost and break-even volume.",
                input_type="currency_inr",
                unit="₹/month",
                explanation="Total monthly salaries/wages for plant operators and supervisors.",
                priority_rank=7,
                quick_mode_include=False,
            ),
            QuestionSpec(
                id="workers_count",
                section="Operating Overhead",
                label="How many production workers will operate the plant?",
                why_it_matters="Enables Total Product (TP), Average Product (AP), and Marginal Product (MP) productivity modelling.",
                input_type="number",
                unit="workers",
                explanation="Number of direct production workers.",
                priority_rank=8,
                quick_mode_include=False,
                required_for_core_math=False,
                min_value=1.0,
            ),
            QuestionSpec(
                id="monthly_marketing_budget_inr",
                section="Operating Overhead",
                label="What is your monthly sales & distributor outreach budget?",
                why_it_matters="Funds B2B dealer/buyer acquisition.",
                input_type="currency_inr",
                unit="₹/month",
                explanation="Monthly sales and marketing spend.",
                priority_rank=9,
                quick_mode_include=False,
            ),
        ]

    if primary_engine_model == "Marketplace":
        return [
            QuestionSpec(
                id="avg_transaction_value_inr",
                section="Marketplace Economics",
                label="What is the expected average order / transaction value (GMV per order)?",
                why_it_matters="Platform revenue is a percentage of GMV; small order values require high volume to sustain.",
                input_type="currency_inr",
                unit="₹/transaction",
                explanation="Average rupee value paid by a buyer per completed order.",
                priority_rank=1,
                quick_mode_include=True,
                suggested_answers=["₹400", "₹1,500", "₹5,000"],
            ),
            QuestionSpec(
                id="commission_pct",
                section="Marketplace Economics",
                label="What commission or take-rate percentage will your platform charge?",
                why_it_matters="Directly converts GMV into net platform revenue.",
                input_type="percentage",
                unit="%",
                explanation="Typical marketplace commissions range from 8%–25% depending on category.",
                priority_rank=2,
                quick_mode_include=True,
                min_value=0.1,
                max_value=100.0,
                suggested_answers=["10%", "15%", "20%"],
            ),
            QuestionSpec(
                id="monthly_transactions",
                section="Marketplace Economics",
                label="How many monthly completed transactions do you target in Year 1?",
                why_it_matters="Determines net platform revenue and liquidity viability.",
                input_type="number",
                unit="transactions/month",
                explanation="Expected completed orders per month once both buyer and seller sides launch.",
                priority_rank=3,
                quick_mode_include=True,
                suggested_answers=["500/mo", "2,000/mo", "5,000/mo"],
            ),
            QuestionSpec(
                id="monthly_marketing_budget_inr",
                section="Liquidity & Costs",
                label="What monthly budget do you plan to acquire both buyers and sellers?",
                why_it_matters="Two-sided marketplaces require dual-side acquisition spend to overcome cold start.",
                input_type="currency_inr",
                unit="₹/month",
                explanation="Monthly acquisition spend across supply onboarding and buyer demand.",
                priority_rank=4,
                quick_mode_include=True,
                suggested_answers=["₹50,000/mo", "₹1.5 lakh/mo", "₹3 lakh/mo"],
            ),
            QuestionSpec(
                id="monthly_operating_expenses_inr",
                section="Liquidity & Costs",
                label="What are your expected monthly fixed operating, tech & support costs?",
                why_it_matters="Sets fixed burn rate and break-even transaction volume.",
                input_type="currency_inr",
                unit="₹/month",
                explanation="Monthly team, cloud, support, and ops overhead.",
                priority_rank=5,
                quick_mode_include=True,
                suggested_answers=["₹80,000/mo", "₹1.8 lakh/mo", "₹4 lakh/mo"],
            ),
            QuestionSpec(
                id="payment_gateway_fee_pct",
                section="Liquidity & Costs",
                label="What variable payment gateway / transaction handling fee (%) applies per order?",
                why_it_matters="Deducted directly from your take-rate margin on every order.",
                input_type="percentage",
                unit="%",
                explanation="Typically 2%–3% for UPI/cards/payouts in India.",
                priority_rank=6,
                quick_mode_include=False,
                min_value=0.0,
                max_value=50.0,
            ),
            QuestionSpec(
                id="development_cost_upfront_inr",
                section="Liquidity & Costs",
                label="What upfront platform/app development cost is expected?",
                why_it_matters="Sets Day-1 CapEx requirement.",
                input_type="currency_inr",
                unit="₹ (one-time)",
                explanation="Initial web/mobile marketplace build cost.",
                priority_rank=7,
                quick_mode_include=False,
            ),
            QuestionSpec(
                id="active_sellers_count",
                section="Liquidity & Costs",
                label="Target active sellers / service providers in Year 1",
                why_it_matters="Tracks supply-side liquidity density.",
                input_type="number",
                unit="sellers",
                priority_rank=8,
                quick_mode_include=False,
                required_for_core_math=False,
                explanation="Number of active providers on the marketplace.",
            ),
            QuestionSpec(
                id="active_buyers_count",
                section="Liquidity & Costs",
                label="Target active monthly buyers",
                why_it_matters="Tracks buyer repeat frequency and acquisition efficiency.",
                input_type="number",
                unit="buyers",
                priority_rank=9,
                quick_mode_include=False,
                required_for_core_math=False,
                explanation="Unique monthly transacting buyers.",
            ),
        ]

    if primary_engine_model == "Service-based":
        return [
            QuestionSpec(
                id="service_price_inr",
                section="Service Pricing & Capacity",
                label="What average fee will you charge per client engagement or project?",
                why_it_matters="Determines revenue per billable engagement and required client count.",
                input_type="currency_inr",
                unit="₹/service",
                explanation="Average fee per project, retainer, or service visit.",
                priority_rank=1,
                quick_mode_include=True,
                suggested_answers=["₹5,000", "₹25,000", "₹75,000"],
            ),
            QuestionSpec(
                id="monthly_clients",
                section="Service Pricing & Capacity",
                label="How many billable clients or engagements can you serve per month?",
                why_it_matters="Defines revenue ceiling and delivery staff utilization.",
                input_type="number",
                unit="clients/month",
                explanation="Monthly active client engagements.",
                priority_rank=2,
                quick_mode_include=True,
                suggested_answers=["8 clients/mo", "20 clients/mo", "50 clients/mo"],
            ),
            QuestionSpec(
                id="cost_per_service_inr",
                section="Delivery & Team Costs",
                label="What direct variable cost (contractors, travel, consumables) goes into each job?",
                why_it_matters="Sets contribution margin per service delivered.",
                input_type="currency_inr",
                unit="₹/service",
                explanation="Direct costs incurred per client job.",
                priority_rank=3,
                quick_mode_include=True,
                suggested_answers=["₹1,000", "₹6,000", "₹20,000"],
            ),
            QuestionSpec(
                id="monthly_payroll_inr",
                section="Delivery & Team Costs",
                label="What is your expected monthly staff payroll?",
                why_it_matters="Payroll is typically the largest fixed cost for service businesses.",
                input_type="currency_inr",
                unit="₹/month",
                explanation="Total monthly salaries for delivery staff.",
                priority_rank=4,
                quick_mode_include=True,
                suggested_answers=["₹0 (solo founder)", "₹80,000/mo", "₹2 lakh/mo"],
            ),
            QuestionSpec(
                id="monthly_operating_expenses_inr",
                section="Delivery & Team Costs",
                label="What are your other monthly fixed expenses (office, software, marketing)?",
                why_it_matters="Determines total monthly break-even threshold.",
                input_type="currency_inr",
                unit="₹/month",
                explanation="Fixed monthly overhead excluding variable job costs.",
                priority_rank=5,
                quick_mode_include=True,
                suggested_answers=["₹25,000/mo", "₹60,000/mo", "₹1.2 lakh/mo"],
            ),
            QuestionSpec(
                id="monthly_marketing_budget_inr",
                section="Acquisition & Retention",
                label="Monthly client acquisition / marketing budget",
                why_it_matters="Used to compute CAC.",
                input_type="currency_inr",
                unit="₹/month",
                explanation="Monthly lead-generation and outreach spend.",
                priority_rank=6,
                quick_mode_include=False,
            ),
            QuestionSpec(
                id="client_retention_months",
                section="Acquisition & Retention",
                label="Average client retention / repeat cycles (months)",
                why_it_matters="Used to compute client Lifetime Value (LTV).",
                input_type="number",
                unit="months",
                explanation="Average months a client stays active.",
                priority_rank=7,
                quick_mode_include=False,
                min_value=1.0,
            ),
            QuestionSpec(
                id="employee_count",
                section="Delivery & Team Costs",
                label="Number of delivery employees",
                why_it_matters="Helps model billable capacity.",
                input_type="number",
                unit="employees",
                explanation="Salaried delivery team size.",
                priority_rank=8,
                quick_mode_include=False,
                required_for_core_math=False,
            ),
        ]

    # Hybrid / Generic fallback
    return [
        QuestionSpec(
            id="selling_price_per_unit_inr",
            section="Unit Pricing & Demand",
            label="What average price or revenue per customer order/engagement do you expect?",
            why_it_matters="Forms the top-line basis for unit economics and break-even volume.",
            input_type="currency_inr",
            unit="₹/unit",
            explanation="Average selling price per unit, order, or customer transaction.",
            priority_rank=1,
            quick_mode_include=True,
            suggested_answers=["₹500", "₹1,500", "₹5,000"],
        ),
        QuestionSpec(
            id="expected_monthly_units",
            section="Unit Pricing & Demand",
            label="How many monthly orders, units, or customers do you target?",
            why_it_matters="Establishes monthly revenue scale.",
            input_type="number",
            unit="units/month",
            explanation="Expected monthly transaction or customer volume.",
            priority_rank=2,
            quick_mode_include=True,
            suggested_answers=["100/mo", "400/mo", "1,000/mo"],
        ),
        QuestionSpec(
            id="variable_cost_per_unit_inr",
            section="Costs & Margin",
            label="What is the direct variable cost per unit/order?",
            why_it_matters="Determines contribution margin per unit.",
            input_type="currency_inr",
            unit="₹/unit",
            explanation="Direct delivery, material, or transaction processing cost per unit.",
            priority_rank=3,
            quick_mode_include=True,
            suggested_answers=["₹200", "₹650", "₹2,000"],
        ),
        QuestionSpec(
            id="monthly_operating_expenses_inr",
            section="Costs & Margin",
            label="What are your expected monthly fixed operating expenses?",
            why_it_matters="Sets fixed monthly burn and break-even volume.",
            input_type="currency_inr",
            unit="₹/month",
            explanation="Monthly salaries, rent, tools, and admin costs.",
            priority_rank=4,
            quick_mode_include=True,
            suggested_answers=["₹40,000/mo", "₹1 lakh/mo", "₹2.5 lakh/mo"],
        ),
        QuestionSpec(
            id="monthly_marketing_budget_inr",
            section="Acquisition & Capital",
            label="What monthly marketing budget do you plan?",
            why_it_matters="Drives CAC and customer growth rate.",
            input_type="currency_inr",
            unit="₹/month",
            explanation="Monthly spend on acquiring customers.",
            priority_rank=5,
            quick_mode_include=True,
            suggested_answers=["₹20,000/mo", "₹60,000/mo", "₹1.5 lakh/mo"],
        ),
        QuestionSpec(
            id="upfront_setup_cost_inr",
            section="Acquisition & Capital",
            label="Upfront setup & launch investment (₹)",
            why_it_matters="Establishes initial CapEx need.",
            input_type="currency_inr",
            unit="₹ (one-time)",
            explanation="Initial build, inventory, or setup expenditure.",
            priority_rank=6,
            quick_mode_include=False,
        ),
        QuestionSpec(
            id="repeat_orders_per_customer",
            section="Acquisition & Capital",
            label="Expected lifetime repeat orders per customer",
            why_it_matters="Needed to compute Customer Lifetime Value (LTV).",
            input_type="number",
            unit="orders",
            explanation="Average lifetime purchases per customer.",
            priority_rank=7,
            quick_mode_include=False,
            min_value=1.0,
        ),
    ]


def get_adaptive_questions(
    primary_engine_model: str,
    existing_answers: dict[str, Any] | None = None,
    startup_stage: str = "Idea Stage",
    assessment_mode: str = "quick",
) -> list[dict[str, Any]]:
    """Return prioritized questions tailored to classification, stage, mode, and conditions."""
    answers = existing_answers or {}
    specs = _questions_for_engine_family(primary_engine_model, startup_stage) + _common_readiness_questions()

    if assessment_mode == "quick":
        specs = [q for q in specs if q.quick_mode_include]

    specs.sort(key=lambda q: q.priority_rank)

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


def estimate_research_fallback(
    question: dict[str, Any],
    primary_engine_model: str,
    answers: dict[str, Any],
) -> dict[str, Any]:
    """
    Generate a clearly labelled AI-ESTIMATED preliminary benchmark when a user asks
    VentureBoard to 'Research this for me'. Never claims EXTERNALLY VERIFIED without RAG.
    """
    qid = question["id"]

    # Derive contextual price-anchored defaults if price is already known
    price = _extract_existing_num(
        answers,
        ("selling_price_per_unit_inr", "subscription_price_inr", "service_price_inr", "avg_transaction_value_inr"),
    )

    benchmarks: dict[str, tuple[Any, str]] = {
        "sourcing_approach": (
            "Third-Party / Contract Manufacturing",
            "Standard asset-light D2C launch strategy in India (contract manufacturing avoids heavy plant CapEx).",
        ),
        "selling_price_per_unit_inr": (
            899 if primary_engine_model == "D2C / E-commerce" else 450,
            f"Preliminary Indian mid-market benchmark price for {primary_engine_model}.",
        ),
        "subscription_price_inr": (
            1499,
            "Indicative Indian SME SaaS monthly pricing tier benchmark (₹1,499/month).",
        ),
        "expected_customers": (
            120,
            "Preliminary Year-1 active account benchmark for a focused regional B2B/subscription launch.",
        ),
        "expected_monthly_units": (
            350,
            f"Preliminary monthly volume estimate for an early-stage {primary_engine_model} brand.",
        ),
        "variable_cost_per_unit_inr": (
            round(price * 0.38, 0) if price else 340,
            "Estimated at ~38% of selling price covering COGS, packaging, shipping, and payment fees (~62% gross margin).",
        ),
        "development_cost_upfront_inr": (
            350000,
            "Indicative MVP software build budget in India for an initial v1 release.",
        ),
        "upfront_setup_cost_inr": (
            300000,
            "Indicative initial inventory batch, branding, storefront, and compliance launch budget.",
        ),
        "monthly_operating_expenses_inr": (
            75000,
            "Lean early-stage monthly fixed overhead (tools, basic rent/utilities, core admin).",
        ),
        "monthly_marketing_budget_inr": (
            50000,
            "Starter monthly digital/performance acquisition test budget in India.",
        ),
        "monthly_new_customers": (
            18,
            "Indicative monthly new customer conversion at starter acquisition spend.",
        ),
        "monthly_churn_pct": (
            4.0,
            "Typical early-stage monthly SaaS churn benchmark (4%/month).",
        ),
        "hosting_cost_monthly_inr": (
            15000,
            "Starter cloud hosting and API infrastructure estimate.",
        ),
        "avg_transaction_value_inr": (
            1200,
            "Indicative average consumer/SME marketplace order size in India.",
        ),
        "commission_pct": (
            14.0,
            "Typical Indian marketplace platform commission benchmark (12%–18%).",
        ),
        "monthly_transactions": (
            600,
            "Preliminary monthly order volume for a city-level marketplace launch.",
        ),
        "machinery_investment_inr": (
            1000000,
            "Indicative small-scale manufacturing setup investment (₹10 lakh).",
        ),
        "raw_material_cost_per_unit_inr": (
            round(price * 0.42, 0) if price else 190,
            "Estimated raw material share (~42% of ex-factory price).",
        ),
        "expected_monthly_production": (
            2000,
            "Indicative small-batch monthly production volume.",
        ),
        "service_price_inr": (
            18000,
            "Indicative Indian B2B/professional service fee per engagement.",
        ),
        "monthly_clients": (
            15,
            "Indicative monthly billable engagements for a lean service team.",
        ),
        "cost_per_service_inr": (
            round(price * 0.30, 0) if price else 5400,
            "Estimated direct contractor/delivery cost (~30% of fee).",
        ),
        "monthly_payroll_inr": (
            120000,
            "Indicative starter payroll for 2–3 delivery associates.",
        ),
        "estimated_tam_inr": (
            250000000,
            "Preliminary regional category estimate (₹25 crore) — replace with verified external market study in RAG phase.",
        ),
        "competitor_count": (
            6,
            "Assumed moderate competitive intensity pending local competitor scan.",
        ),
        "differentiation_strength": ("3", "Neutral baseline differentiation score (3/5) until validated."),
        "technical_readiness": ("2", "Early prototype/planning readiness baseline (2/5)."),
        "regulatory_complexity": ("2", "Standard Indian GST & registration baseline (2/5)."),
        "founder_domain_experience_years": (2, "Assumed 2 years baseline domain familiarity."),
    }

    val, rationale = benchmarks.get(
        qid,
        (None, "No reliable benchmark available; remains marked UNKNOWN until external research or user input is added."),
    )

    return {
        "question_id": qid,
        "estimated_value": val,
        "status": "AI-ESTIMATED" if val is not None else "UNKNOWN",
        "rationale": rationale,
        "limitation": "External live RAG web search is not yet connected; value is disclosed as an AI-ESTIMATED preliminary benchmark.",
    }


def validate_and_summarize_answers(
    primary_engine_model: str,
    answers: dict[str, Any],
    startup_stage: str = "Idea Stage",
    assessment_mode: str = "quick",
) -> dict[str, Any]:
    """
    Validate submitted answers and compute THREE independent indicators:
    1. information_completeness_pct (strictly confirmed USER-PROVIDED answers — never counts placeholders/estimates!)
    2. evidence_quality_pct (weighted quality across USER-PROVIDED, AI-ESTIMATED, UNKNOWN)
    3. research_coverage_pct (how much of non-user-provided gaps have benchmark/research coverage)
    """
    questions = get_adaptive_questions(
        primary_engine_model,
        answers,
        startup_stage=startup_stage,
        assessment_mode=assessment_mode,
    )
    errors: list[dict[str, str]] = []
    warnings: list[str] = []
    missing_required: list[dict[str, str]] = []
    unknown_fields: list[dict[str, str]] = []
    research_requested_fields: list[dict[str, str]] = []
    estimated_fields: list[dict[str, str]] = []

    user_answered_count = 0
    evidence_points = 0.0
    covered_by_research_or_est = 0

    for q in questions:
        qid = q["id"]
        entry = answers.get(qid)
        if not isinstance(entry, dict):
            if q["required_for_core_math"]:
                missing_required.append({"id": qid, "label": q["label"], "unit": q["unit"]})
            continue

        status = entry.get("status")
        is_unknown = bool(entry.get("is_unknown", False)) or status == "UNKNOWN"
        research_req = bool(entry.get("research_requested", False)) or status == "RESEARCH_REQUESTED"
        val = entry.get("value")

        # Parse natural-language answer text if numeric value wasn't explicitly typed
        if (val is None or val == "") and entry.get("answer_text") and q["input_type"] in (
            "currency_inr",
            "number",
            "percentage",
        ):
            parsed = parse_natural_language_answer(entry.get("answer_text"), q["input_type"])
            if parsed is not None:
                val = parsed

        if is_unknown:
            unknown_fields.append({"id": qid, "label": q["label"], "unit": q["unit"]})
            if research_req:
                research_requested_fields.append({"id": qid, "label": q["label"], "unit": q["unit"]})
            continue

        if status == "AI-ESTIMATED" and val not in (None, ""):
            estimated_fields.append({"id": qid, "label": q["label"], "unit": q["unit"]})
            evidence_points += 0.45
            covered_by_research_or_est += 1
            continue

        if status in ("EXTERNALLY VERIFIED", "RESEARCHED ESTIMATE") and val not in (None, ""):
            evidence_points += 0.9 if status == "EXTERNALLY VERIFIED" else 0.75
            covered_by_research_or_est += 1
            continue

        if val is None or val == "":
            if research_req:
                research_requested_fields.append({"id": qid, "label": q["label"], "unit": q["unit"]})
            elif q["required_for_core_math"]:
                missing_required.append({"id": qid, "label": q["label"], "unit": q["unit"]})
            continue

        # Validate numeric bounds for USER-PROVIDED values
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

        # Confirmed USER-PROVIDED response
        user_answered_count += 1
        evidence_points += 1.0

    # Cross-field domain checks
    if primary_engine_model == "Manufacturing":
        prod = _get_num(answers, "expected_monthly_production")
        cap = _get_num(answers, "production_capacity")
        if prod is not None and cap is not None and cap > 0 and prod > cap:
            warnings.append(
                f"Expected monthly production ({int(prod):,} units) exceeds maximum capacity ({int(cap):,} units)."
            )

    total_questions = len(questions)
    required_questions = [q for q in questions if q["required_for_core_math"]]
    populated_required = sum(
        1
        for q in required_questions
        if isinstance(answers.get(q["id"]), dict)
        and not answers[q["id"]].get("is_unknown")
        and answers[q["id"]].get("value") not in (None, "")
    )

    information_completeness_pct = (
        round((user_answered_count / total_questions) * 100.0, 1) if total_questions > 0 else 0.0
    )
    evidence_quality_pct = (
        round((evidence_points / total_questions) * 100.0, 1) if total_questions > 0 else 0.0
    )
    gap_count = max(0, total_questions - user_answered_count)
    research_coverage_pct = (
        100.0
        if gap_count == 0
        else round((covered_by_research_or_est / gap_count) * 100.0, 1)
    )
    core_coverage_pct = (
        round((populated_required / len(required_questions)) * 100.0, 1)
        if required_questions
        else 100.0
    )

    return {
        "assessment_mode": assessment_mode,
        "startup_stage": startup_stage,
        "total_questions": total_questions,
        "answered_count": user_answered_count,
        "estimated_count": len(estimated_fields),
        "unknown_count": len(unknown_fields),
        "research_requested_count": len(research_requested_fields),
        "missing_required_count": len(missing_required),
        # Three independent indicators (also keep completion_pct alias for UI compatibility)
        "completion_pct": information_completeness_pct,
        "information_completeness_pct": information_completeness_pct,
        "evidence_quality_pct": evidence_quality_pct,
        "research_coverage_pct": research_coverage_pct,
        "core_math_coverage_pct": core_coverage_pct,
        "missing_required": missing_required,
        "unknown_fields": unknown_fields,
        "research_requested_fields": research_requested_fields,
        "estimated_fields": estimated_fields,
        "validation_errors": errors,
        "warnings": warnings,
        "sufficient_for_preliminary_evaluation": populated_required >= min(4, len(required_questions)),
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


def _extract_existing_num(answers: dict[str, Any], keys: tuple[str, ...]) -> float | None:
    for k in keys:
        v = _get_num(answers, k)
        if v is not None:
            return v
    return None

"""Deterministic Python Financial Analysis Engine (INR-first, zero LLM math)."""

from __future__ import annotations

from typing import Any

from app.core.model_inputs import NormalizedStartupInputs


ANNUAL_DISCOUNT_RATE = 0.12  # 12% standard Indian startup WACC / hurdle rate


def _solve_irr_monthly(cash_flows: list[float]) -> float | None:
    """Solve annualized IRR (%) via bisection if cash flows change sign; else None."""
    if len(cash_flows) < 2:
        return None
    has_pos = any(c > 0 for c in cash_flows[1:])
    has_neg = cash_flows[0] < 0 or any(c < 0 for c in cash_flows)
    if not (has_pos and has_neg):
        return None

    def npv(r_m: float) -> float:
        return sum(cf / ((1.0 + r_m) ** t) for t, cf in enumerate(cash_flows))

    low, high = -0.5, 1.0  # -50% to +100% monthly
    f_low, f_high = npv(low), npv(high)
    if f_low * f_high > 0:
        return None

    for _ in range(80):
        mid = (low + high) / 2.0
        f_mid = npv(mid)
        if abs(f_mid) < 1e-4:
            low = high = mid
            break
        if f_low * f_mid <= 0:
            high = mid
            f_high = f_mid
        else:
            low = mid
            f_low = f_mid

    monthly_r = (low + high) / 2.0
    annual_irr = (((1.0 + monthly_r) ** 12) - 1.0) * 100.0
    return round(annual_irr, 1)


def _metric_entry(
    key: str,
    label: str,
    value: float | str | None,
    unit: str,
    formula: str,
    explanation: str,
    missing_inputs: list[str] | None = None,
    provenance: str = "calculated",
    status: str | None = None,
) -> dict[str, Any]:
    resolved_status = status or ("calculated" if value is not None else "insufficient_data")
    return {
        "key": key,
        "label": label,
        "value": round(value, 2) if isinstance(value, float) else value,
        "unit": unit,
        "formula": formula,
        "explanation": explanation,
        "provenance": provenance,
        "status": resolved_status,
        "missing_inputs": missing_inputs or [],
    }


def compute_financial_analysis(
    inputs: NormalizedStartupInputs,
    growth_rate_monthly_pct: float = 4.0,
) -> dict[str, Any]:
    """Compute complete financial metrics, 24-month cash flow, and assumptions register."""
    assumptions: list[dict[str, Any]] = list(inputs.assumptions_register)

    p = inputs.selling_price_per_unit_inr
    q = inputs.monthly_volume_units
    v = inputs.variable_cost_per_unit_inr
    fc = inputs.monthly_fixed_cost_inr
    capex = inputs.upfront_capex_inr
    avail_cap = inputs.available_capital_inr
    marketing = inputs.monthly_marketing_budget_inr

    # Core monthly revenue & expenses at steady Year-1 target run-rate
    monthly_revenue = (p * q) if (p is not None and q is not None) else None
    annual_revenue = (monthly_revenue * 12.0) if monthly_revenue is not None else None
    monthly_vc = (v * q) if (v is not None and q is not None) else None
    monthly_total_expenses = (
        (fc + monthly_vc) if (fc is not None and monthly_vc is not None) else None
    )

    gross_profit_monthly = (
        (monthly_revenue - monthly_vc)
        if (monthly_revenue is not None and monthly_vc is not None)
        else None
    )
    gross_margin_pct = (
        ((gross_profit_monthly / monthly_revenue) * 100.0)
        if (gross_profit_monthly is not None and monthly_revenue and monthly_revenue > 0)
        else None
    )

    net_profit_monthly = (
        (monthly_revenue - monthly_total_expenses)
        if (monthly_revenue is not None and monthly_total_expenses is not None)
        else None
    )
    net_profit_annual = (net_profit_monthly * 12.0) if net_profit_monthly is not None else None
    net_margin_pct = (
        ((net_profit_monthly / monthly_revenue) * 100.0)
        if (net_profit_monthly is not None and monthly_revenue and monthly_revenue > 0)
        else None
    )

    cm_unit = (p - v) if (p is not None and v is not None) else None
    cm_ratio_pct = ((cm_unit / p) * 100.0) if (cm_unit is not None and p and p > 0) else None

    bep_units = (
        (fc / cm_unit) if (fc is not None and cm_unit is not None and cm_unit > 0) else None
    )
    bep_revenue = (bep_units * p) if (bep_units is not None and p is not None) else None

    # MRR / ARR only for recurring revenue models
    is_recurring = inputs.business_model in ("SaaS", "Subscription", "Licensing")
    mrr = monthly_revenue if is_recurring else None
    arr = (mrr * 12.0) if mrr is not None else None

    # CAC calculation
    cac: float | None = None
    cac_missing: list[str] = []
    if marketing is not None:
        new_cust = inputs.monthly_new_customers
        if new_cust is None and inputs.business_model != "SaaS" and q is not None and q > 0:
            # For non-SaaS models without separate new_customers input, assume 35% of monthly volume are new customers unless overridden
            new_cust = max(1.0, q * 0.35)
            assumptions.append(
                {
                    "variable": "monthly_new_customers_proxy",
                    "label": "New customers acquired per month (proxy)",
                    "value": round(new_cust, 1),
                    "source": "estimated",
                    "note": "Estimated as 35% of monthly customer/order volume for non-subscription models.",
                }
            )
        if new_cust is not None and new_cust > 0:
            cac = marketing / new_cust
        else:
            cac_missing.append("Monthly new customers acquired")
    else:
        cac_missing.append("Monthly marketing budget (₹)")

    # LTV calculation
    ltv: float | None = None
    ltv_missing: list[str] = []
    if cm_unit is not None:
        if inputs.business_model in ("SaaS", "Subscription", "Licensing"):
            if inputs.monthly_churn_pct is not None and inputs.monthly_churn_pct > 0:
                avg_lifespan_months = 100.0 / inputs.monthly_churn_pct
                ltv = cm_unit * avg_lifespan_months
            elif inputs.monthly_churn_pct == 0:
                ltv_missing.append("Non-zero monthly churn rate (%) to bound LTV")
            else:
                ltv_missing.append("Expected monthly churn rate (%)")
        elif inputs.business_model == "Service-based":
            if inputs.client_retention_months is not None and inputs.client_retention_months > 0:
                ltv = cm_unit * inputs.client_retention_months
            else:
                ltv_missing.append("Average client retention (months)")
        else:
            orders = inputs.repeat_orders
            if orders is not None and orders > 0:
                ltv = cm_unit * orders
            else:
                ltv_missing.append("Expected repeat orders / lifetime purchases per customer")
    else:
        ltv_missing.append("Contribution margin per unit (Price - Variable Cost)")

    ltv_cac_ratio = (ltv / cac) if (ltv is not None and cac is not None and cac > 0) else None

    # 24-Month Cash Flow Schedule (explicit ramp model when core revenue & costs exist)
    cash_flow_monthly: list[dict[str, Any]] = []
    quarterly_cash_flow: list[dict[str, Any]] = []
    initial_investment = capex if capex is not None else 0.0
    burn_rate: float | None = None
    cash_runway_months: float | str | None = None
    break_even_month: int | None = None
    npv_inr: float | None = None
    irr_pct: float | None = None
    roi_pct: float | None = None
    min_cumulative_cash: float | None = None

    if (
        monthly_revenue is not None
        and monthly_total_expenses is not None
        and monthly_vc is not None
        and fc is not None
    ):
        assumptions.append(
            {
                "variable": "revenue_ramp_schedule",
                "label": "Year 1 volume ramp & Year 2 growth",
                "value": f"30% M1 → 100% M6, +{growth_rate_monthly_pct}%/mo M7–M24",
                "source": "estimated",
                "note": "Models gradual launch ramp in Months 1–6 before reaching steady target volume, then compounding monthly growth.",
            }
        )
        assumptions.append(
            {
                "variable": "annual_discount_rate",
                "label": "Discount rate for NPV (WACC)",
                "value": f"{int(ANNUAL_DISCOUNT_RATE * 100)}% p.a.",
                "source": "estimated",
                "note": "Standard Indian early-stage venture discount benchmark for discounted cash flow.",
            }
        )

        ramp_factors = [0.30, 0.45, 0.60, 0.75, 0.88, 1.0]
        monthly_growth_factor = 1.0 + (growth_rate_monthly_pct / 100.0)
        monthly_discount = ((1.0 + ANNUAL_DISCOUNT_RATE) ** (1.0 / 12.0)) - 1.0

        starting_cash = (avail_cap - initial_investment) if avail_cap is not None else -initial_investment
        cum_profit = -initial_investment
        cash_balance = starting_cash
        cf_stream = [-initial_investment]
        negative_months_burn: list[float] = []
        min_cum = cum_profit

        for m in range(1, 25):
            if m <= 6:
                scale = ramp_factors[m - 1]
            else:
                scale = min(3.0, monthly_growth_factor ** (m - 6))

            rev_m = monthly_revenue * scale
            vc_m = monthly_vc * scale
            exp_m = fc + vc_m
            net_m = rev_m - exp_m

            cum_profit += net_m
            cash_balance += net_m
            min_cum = min(min_cum, cum_profit)
            cf_stream.append(net_m)

            if net_m < 0:
                negative_months_burn.append(abs(net_m))
            if break_even_month is None and cum_profit >= 0:
                break_even_month = m

            cash_flow_monthly.append(
                {
                    "month": m,
                    "label": f"M{m}",
                    "revenue": round(rev_m, 0),
                    "expenses": round(exp_m, 0),
                    "net_cash_flow": round(net_m, 0),
                    "cumulative_profit": round(cum_profit, 0),
                    "cash_balance": round(cash_balance, 0),
                }
            )

        min_cumulative_cash = round(min_cum, 0)

        # Quarterly rollup for Overview & Financial charts
        for q_idx in range(8):
            chunk = cash_flow_monthly[q_idx * 3 : (q_idx + 1) * 3]
            year_num = 1 if q_idx < 4 else 2
            q_num = (q_idx % 4) + 1
            quarterly_cash_flow.append(
                {
                    "period": f"Y{year_num} Q{q_num}",
                    "revenue": round(sum(x["revenue"] for x in chunk), 0),
                    "expenses": round(sum(x["expenses"] for x in chunk), 0),
                    "net_cash_flow": round(sum(x["net_cash_flow"] for x in chunk), 0),
                }
            )

        # Monthly Burn & Cash Runway
        if negative_months_burn:
            burn_rate = sum(negative_months_burn[:3]) / min(3, len(negative_months_burn))
            if avail_cap is not None:
                post_capex_cash = avail_cap - initial_investment
                if post_capex_cash <= 0:
                    cash_runway_months = 0.0
                else:
                    cash_runway_months = round(post_capex_cash / burn_rate, 1)
        else:
            burn_rate = 0.0
            cash_runway_months = "Self-sustaining (Cash-Flow Positive)"

        # NPV over 24 months
        npv_val = sum(cf / ((1.0 + monthly_discount) ** idx) for idx, cf in enumerate(cf_stream))
        npv_inr = round(npv_val, 0)

        # IRR over 24 months
        irr_pct = _solve_irr_monthly(cf_stream)

        # 24-month ROI against total capital committed
        capital_base = max(initial_investment, abs(min_cum)) if max(initial_investment, abs(min_cum)) > 0 else (avail_cap or 0.0)
        if capital_base > 0:
            total_24m_net = sum(cf_stream[1:])
            roi_pct = round(((total_24m_net - initial_investment) / capital_base) * 100.0, 1)

    # Required initial capital = upfront CapEx + maximum cumulative working capital deficit
    recommended_capital_inr: float | None = None
    if capex is not None and min_cumulative_cash is not None:
        recommended_capital_inr = round(abs(min(min_cumulative_cash, -capex)), 0)
    elif capex is not None:
        recommended_capital_inr = round(capex, 0)

    capital_gap_inr = (
        round(avail_cap - recommended_capital_inr, 0)
        if (avail_cap is not None and recommended_capital_inr is not None)
        else None
    )

    # Cost distribution percentages from actual cost items
    total_monthly_cost_sum = sum(item["monthly_amount"] for item in inputs.cost_breakdown_items)
    palette = ["#172B4D", "#0A66C2", "#26865B", "#4C9AFF", "#D69E36", "#8C95A3"]
    cost_distribution = []
    if total_monthly_cost_sum > 0:
        for idx, item in enumerate(inputs.cost_breakdown_items):
            amt = item["monthly_amount"]
            cost_distribution.append(
                {
                    "category": item["category"],
                    "monthly_amount": round(amt, 0),
                    "annual_amount": round(amt * 12.0, 0),
                    "percentage": round((amt / total_monthly_cost_sum) * 100.0, 1),
                    "color": palette[idx % len(palette)],
                }
            )

    metrics = [
        _metric_entry(
            "available_capital",
            "Available Startup Capital",
            avail_cap,
            "₹",
            "User-committed initial capital",
            "Capital currently available to fund upfront setup and early operating deficits.",
            missing_inputs=[] if avail_cap is not None else ["Available startup capital (₹)"],
            provenance="user_input",
        ),
        _metric_entry(
            "initial_investment",
            "Upfront CapEx / Setup Investment",
            capex,
            "₹",
            "Upfront machinery, development, or setup cost",
            "One-time capital expenditure required prior to commercial launch.",
            missing_inputs=[] if capex is not None else ["Upfront development / machinery / setup cost (₹)"],
            provenance="user_input",
        ),
        _metric_entry(
            "recommended_capital",
            "Total Capital Required (CapEx + Trough Burn)",
            recommended_capital_inr,
            "₹",
            "max(Upfront CapEx, Peak Cumulative Cash Deficit)",
            "Minimum funding required to survive early launch ramp until cash flow turns positive.",
            missing_inputs=[] if recommended_capital_inr is not None else ["Revenue, expense, or CapEx inputs"],
        ),
        _metric_entry(
            "monthly_revenue",
            "Monthly Revenue (Target Run-Rate)",
            monthly_revenue,
            "₹/month",
            "Selling Price × Monthly Volume",
            "Expected monthly top-line revenue at steady Year-1 volume.",
            missing_inputs=([] if p is not None else ["Selling price (₹)"]) + ([] if q is not None else ["Monthly volume"]),
        ),
        _metric_entry(
            "annual_revenue",
            "Annualized Revenue (Target Run-Rate)",
            annual_revenue,
            "₹/year",
            "Monthly Revenue × 12",
            "Annualized top-line revenue at Year-1 target run-rate.",
            missing_inputs=[] if annual_revenue is not None else ["Selling price and monthly volume"],
        ),
        _metric_entry(
            "monthly_fixed_expenses",
            "Monthly Fixed Expenses",
            fc,
            "₹/month",
            "Payroll + Overhead + Fixed Marketing",
            "Monthly expenses independent of sales volume.",
            missing_inputs=[] if fc is not None else ["Monthly fixed operating expenses (₹)"],
        ),
        _metric_entry(
            "monthly_variable_expenses",
            "Monthly Variable Expenses",
            monthly_vc,
            "₹/month",
            "Variable Cost per Unit × Monthly Volume",
            "Direct monthly expenses that scale with order or customer count.",
            missing_inputs=([] if v is not None else ["Variable cost per unit (₹)"]) + ([] if q is not None else ["Monthly volume"]),
        ),
        _metric_entry(
            "gross_profit",
            "Monthly Gross Profit",
            gross_profit_monthly,
            "₹/month",
            "Monthly Revenue - Monthly Variable Cost",
            f"Gross margin: {round(gross_margin_pct, 1)}%." if gross_margin_pct is not None else "Profit after direct variable costs.",
            missing_inputs=[] if gross_profit_monthly is not None else ["Revenue and variable cost inputs"],
        ),
        _metric_entry(
            "net_profit",
            "Monthly Net Operating Profit (Steady State)",
            net_profit_monthly,
            "₹/month",
            "Monthly Revenue - (Fixed Cost + Variable Cost)",
            f"Net margin: {round(net_margin_pct, 1)}%." if net_margin_pct is not None else "Operating profit after all monthly expenses.",
            missing_inputs=[] if net_profit_monthly is not None else ["Revenue and expense inputs"],
        ),
        _metric_entry(
            "contribution_margin",
            "Contribution Margin per Unit",
            cm_unit,
            f"₹/{inputs.unit_label}",
            "Price - Variable Cost per Unit",
            f"Contribution margin ratio: {round(cm_ratio_pct, 1)}%." if cm_ratio_pct is not None else "Unit gross contribution.",
            missing_inputs=[] if cm_unit is not None else ["Selling price and variable cost"],
        ),
        _metric_entry(
            "break_even_units",
            "Monthly Break-Even Volume",
            round(bep_units, 1) if bep_units is not None else None,
            f"{inputs.unit_label}s/month",
            "Monthly Fixed Cost / Contribution Margin per Unit",
            "Units per month required to cover all monthly operating costs.",
            missing_inputs=[] if bep_units is not None else ["Fixed cost and positive contribution margin"],
        ),
        _metric_entry(
            "burn_rate",
            "Early-Stage Monthly Burn Rate",
            burn_rate,
            "₹/month",
            "Average monthly net cash deficit during initial ramp",
            "Average cash consumed per month before reaching monthly operating break-even.",
            missing_inputs=[] if burn_rate is not None else ["Revenue and expense inputs"],
        ),
        _metric_entry(
            "cash_runway",
            "Cash Runway",
            cash_runway_months,
            "months" if isinstance(cash_runway_months, float) else "",
            "(Available Capital - Upfront CapEx) / Monthly Burn Rate",
            "Months your available capital can sustain operations before running out of cash.",
            missing_inputs=([] if avail_cap is not None else ["Available startup capital (₹)"]) + ([] if burn_rate is not None else ["Burn rate inputs"]),
        ),
        _metric_entry(
            "cac",
            "Customer Acquisition Cost (CAC)",
            cac,
            "₹/customer",
            "Monthly Marketing Budget / Monthly New Customers",
            "Average acquisition spend required to win one new paying customer.",
            missing_inputs=cac_missing,
        ),
        _metric_entry(
            "ltv",
            "Customer Lifetime Value (LTV)",
            ltv,
            "₹/customer",
            "Contribution Margin per Customer × Expected Retention/Orders",
            "Total contribution margin expected from an average customer over their lifetime.",
            missing_inputs=ltv_missing,
        ),
        _metric_entry(
            "ltv_cac",
            "LTV : CAC Ratio",
            ltv_cac_ratio,
            "×",
            "LTV / CAC",
            "Target healthy benchmark is >= 3.0×. Measures unit growth efficiency.",
            missing_inputs=list(dict.fromkeys(ltv_missing + cac_missing)),
        ),
        _metric_entry(
            "roi",
            "24-Month Return on Investment (ROI)",
            roi_pct,
            "%",
            "((24M Cumulative Net Cash Flow - Upfront CapEx) / Total Capital Peak) × 100",
            "Projected percentage return over 24 months relative to peak capital committed.",
            missing_inputs=[] if roi_pct is not None else ["Revenue, expense, and capital inputs"],
        ),
        _metric_entry(
            "npv",
            "24-Month Net Present Value (NPV)",
            npv_inr,
            "₹",
            "Sum of discounted monthly cash flows at 12% annual hurdle rate",
            "Present rupee value created over 24 months above a 12% cost of capital.",
            missing_inputs=[] if npv_inr is not None else ["24-month cash flow inputs"],
        ),
        _metric_entry(
            "irr",
            "Annualized Internal Rate of Return (IRR)",
            irr_pct,
            "%",
            "Discount rate where 24-month NPV = ₹0",
            "Annualized rate of return implied by the 24-month cash flow stream.",
            missing_inputs=[] if irr_pct is not None else ["Cash flows must include both investment outflow and positive payback"],
        ),
        _metric_entry(
            "mrr",
            "Monthly Recurring Revenue (MRR)",
            mrr,
            "₹/month",
            "Subscription Price × Active Customers",
            "Applicable to SaaS, Subscription, and Licensing models.",
            missing_inputs=([] if (not is_recurring or mrr is not None) else ["Subscription price and customer count"]),
            status=("calculated" if mrr is not None else ("not_applicable" if not is_recurring else "insufficient_data")),
        ),
        _metric_entry(
            "arr",
            "Annual Recurring Revenue (ARR)",
            arr,
            "₹/year",
            "MRR × 12",
            "Applicable to SaaS, Subscription, and Licensing models.",
            missing_inputs=([] if (not is_recurring or arr is not None) else ["Subscription price and customer count"]),
            status=("calculated" if arr is not None else ("not_applicable" if not is_recurring else "insufficient_data")),
        ),
    ]

    return {
        "currency": "INR",
        "locale": "en-IN",
        "metrics": metrics,
        "summary": {
            "available_capital_inr": avail_cap,
            "initial_investment_inr": capex,
            "recommended_capital_inr": recommended_capital_inr,
            "capital_gap_inr": capital_gap_inr,
            "monthly_revenue_inr": round(monthly_revenue, 0) if monthly_revenue is not None else None,
            "annual_revenue_inr": round(annual_revenue, 0) if annual_revenue is not None else None,
            "monthly_fixed_cost_inr": round(fc, 0) if fc is not None else None,
            "monthly_variable_cost_inr": round(monthly_vc, 0) if monthly_vc is not None else None,
            "monthly_total_expenses_inr": round(monthly_total_expenses, 0) if monthly_total_expenses is not None else None,
            "gross_margin_pct": round(gross_margin_pct, 1) if gross_margin_pct is not None else None,
            "net_profit_monthly_inr": round(net_profit_monthly, 0) if net_profit_monthly is not None else None,
            "net_profit_annual_inr": round(net_profit_annual, 0) if net_profit_annual is not None else None,
            "net_margin_pct": round(net_margin_pct, 1) if net_margin_pct is not None else None,
            "break_even_units_monthly": round(bep_units, 1) if bep_units is not None else None,
            "break_even_revenue_monthly_inr": round(bep_revenue, 0) if bep_revenue is not None else None,
            "break_even_month": break_even_month,
            "burn_rate_monthly_inr": round(burn_rate, 0) if burn_rate is not None else None,
            "cash_runway_months": cash_runway_months,
            "cac_inr": round(cac, 0) if cac is not None else None,
            "ltv_inr": round(ltv, 0) if ltv is not None else None,
            "ltv_cac_ratio": round(ltv_cac_ratio, 2) if ltv_cac_ratio is not None else None,
            "roi_pct": roi_pct,
            "npv_inr": npv_inr,
            "irr_pct": irr_pct,
            "mrr_inr": round(mrr, 0) if mrr is not None else None,
            "arr_inr": round(arr, 0) if arr is not None else None,
        },
        "cash_flow_monthly": cash_flow_monthly,
        "quarterly_cash_flow": quarterly_cash_flow,
        "cost_distribution": cost_distribution,
        "assumptions_register": assumptions,
        "evidence_ledger": inputs.ledger_entries,
        "missing_inputs": list(dict.fromkeys(inputs.missing_inputs)),
        "unknown_inputs": list(dict.fromkeys(inputs.unknown_inputs)),
    }

"""Deterministic Python Microeconomics & Cost Analysis Engine."""

from __future__ import annotations

from typing import Any

from app.core.model_inputs import NormalizedStartupInputs


def _metric(
    key: str,
    name: str,
    category: str,
    formula: str,
    unit: str,
    explanation: str,
    input_variables: dict[str, Any],
    result: float | str | None,
    assumptions: list[str] | None = None,
    missing_inputs: list[str] | None = None,
    status: str | None = None,
) -> dict[str, Any]:
    resolved_status = status or ("calculated" if result is not None else "insufficient_data")
    return {
        "key": key,
        "name": name,
        "category": category,
        "status": resolved_status,
        "input_variables": input_variables,
        "formula": formula,
        "result": round(result, 2) if isinstance(result, float) else result,
        "unit": unit,
        "explanation": explanation,
        "assumptions": assumptions or [],
        "missing_inputs": missing_inputs or [],
    }


def compute_economics_analysis(inputs: NormalizedStartupInputs) -> dict[str, Any]:
    """Perform pure Python microeconomic, cost, break-even, and elasticity calculations."""
    metrics: list[dict[str, Any]] = []
    q = inputs.monthly_volume_units
    p = inputs.selling_price_per_unit_inr
    v = inputs.variable_cost_per_unit_inr
    fc = inputs.monthly_fixed_cost_inr
    cap = inputs.production_capacity

    # 1. Production Metrics (TP, AP, MP) — ONLY when physically relevant
    production_relevant = inputs.business_model == "Manufacturing" or (
        inputs.offering_type in ("Product", "Hybrid") and inputs.workers_count is not None
    )
    production_schedule: list[dict[str, Any]] = []

    if production_relevant:
        workers = inputs.workers_count
        if workers is not None and workers >= 1 and q is not None and q > 0:
            base_l = max(1, int(round(workers)))
            # Smooth Cobb-Douglas-like diminishing returns calibrated to (base_l, q)
            max_l = min(base_l + 4, 15)
            prev_tp = 0.0
            for l_units in range(1, max_l + 1):
                ratio = l_units / base_l
                # Diminishing marginal product exponent 0.72
                tp = round(q * (ratio ** 0.72), 1)
                ap = round(tp / l_units, 2)
                mp = round(tp - prev_tp, 2)
                prev_tp = tp
                production_schedule.append(
                    {"labour_units": l_units, "tp": tp, "ap": ap, "mp": mp}
                )
            at_base = production_schedule[base_l - 1]
            metrics.extend(
                [
                    _metric(
                        "total_product",
                        "Total Product (TP)",
                        "production",
                        "TP = Monthly physical output at L workers",
                        f"{inputs.unit_label}s/month",
                        "Total monthly output achieved with your current production workforce.",
                        {"workers": base_l, "expected_output": q},
                        at_base["tp"],
                    ),
                    _metric(
                        "average_product",
                        "Average Product (AP)",
                        "production",
                        "AP = TP / L",
                        f"{inputs.unit_label}s/worker",
                        "Average monthly output produced per worker.",
                        {"TP": at_base["tp"], "L": base_l},
                        at_base["ap"],
                    ),
                    _metric(
                        "marginal_product",
                        "Marginal Product (MP)",
                        "production",
                        "MP = ΔTP / ΔL",
                        f"{inputs.unit_label}s/worker",
                        "Incremental output added by the last worker assuming diminishing marginal returns (exponent 0.72).",
                        {"L": base_l, "TP_L": at_base["tp"]},
                        at_base["mp"],
                        assumptions=["Calibrated using diminishing returns productivity curve (alpha = 0.72)."],
                    ),
                ]
            )
        else:
            missing_prod = []
            if workers is None or workers < 1:
                missing_prod.append("Number of production workers")
            if q is None or q <= 0:
                missing_prod.append("Expected monthly production volume")
            metrics.append(
                _metric(
                    "total_product",
                    "Production Function (TP / AP / MP)",
                    "production",
                    "AP = TP / L; MP = ΔTP / ΔL",
                    f"{inputs.unit_label}s/worker",
                    "Requires both production workforce count and expected monthly output.",
                    {"workers": workers, "expected_output": q},
                    None,
                    missing_inputs=missing_prod,
                )
            )
    else:
        metrics.append(
            _metric(
                "production_not_applicable",
                "Production Metrics (TP / AP / MP)",
                "production",
                "Physical manufacturing production function",
                "N/A",
                f"Not applicable for {inputs.business_model} ({inputs.offering_type}) businesses; cost and unit economics govern operations instead.",
                {"business_model": inputs.business_model},
                "Not Applicable",
                status="not_applicable",
            )
        )

    # 2. Cost Analysis (FC, VC, TC, AFC, AVC, AC, MC, SAC, LAC)
    vc_total = (v * q) if (v is not None and q is not None) else None
    tc_total = (fc + vc_total) if (fc is not None and vc_total is not None) else None
    afc = (fc / q) if (fc is not None and q is not None and q > 0) else None
    avc = v if v is not None else None
    ac = (tc_total / q) if (tc_total is not None and q is not None and q > 0) else None

    over_capacity = bool(cap is not None and cap > 0 and q is not None and q > cap)
    mc = (v * 1.25 if over_capacity else v) if v is not None else None

    cost_missing_fc = [] if fc is not None else ["Monthly fixed operating costs (₹)"]
    cost_missing_vc = []
    if v is None:
        cost_missing_vc.append("Variable cost per unit (₹)")
    if q is None:
        cost_missing_vc.append(f"Expected monthly {inputs.unit_label} volume")

    metrics.extend(
        [
            _metric(
                "fixed_cost",
                "Fixed Cost (FC)",
                "cost",
                "FC = Monthly fixed overhead + payroll + fixed acquisition budget",
                "₹/month",
                "Costs incurred every month regardless of sales or production volume.",
                {"monthly_fixed_cost_inr": fc},
                fc,
                missing_inputs=cost_missing_fc,
            ),
            _metric(
                "variable_cost",
                "Variable Cost (VC)",
                "cost",
                "VC = Variable Cost per Unit × Q",
                "₹/month",
                "Total monthly direct costs that scale directly with output volume.",
                {"variable_cost_per_unit_inr": v, "Q": q},
                vc_total,
                missing_inputs=cost_missing_vc,
            ),
            _metric(
                "total_cost",
                "Total Cost (TC)",
                "cost",
                "TC = FC + VC",
                "₹/month",
                "Combined monthly fixed and variable operating expenditure.",
                {"FC": fc, "VC": vc_total},
                tc_total,
                missing_inputs=list(dict.fromkeys(cost_missing_fc + cost_missing_vc)),
            ),
            _metric(
                "average_fixed_cost",
                "Average Fixed Cost (AFC)",
                "cost",
                "AFC = FC / Q",
                f"₹/{inputs.unit_label}",
                "Fixed overhead allocated per unit; falls as volume increases (economies of utilization).",
                {"FC": fc, "Q": q},
                afc,
                missing_inputs=cost_missing_fc + ([] if q and q > 0 else [f"Monthly {inputs.unit_label} volume"]),
            ),
            _metric(
                "average_variable_cost",
                "Average Variable Cost (AVC)",
                "cost",
                "AVC = VC / Q",
                f"₹/{inputs.unit_label}",
                "Direct variable expense per unit produced or served.",
                {"variable_cost_per_unit_inr": v},
                avc,
                missing_inputs=[] if v is not None else ["Variable cost per unit (₹)"],
            ),
            _metric(
                "average_cost",
                "Average Cost (AC / SAC at Q)",
                "cost",
                "AC = TC / Q = AFC + AVC",
                f"₹/{inputs.unit_label}",
                "Full unit cost including both fixed overhead allocation and variable delivery cost.",
                {"TC": tc_total, "Q": q},
                ac,
                missing_inputs=list(dict.fromkeys(cost_missing_fc + cost_missing_vc)),
            ),
            _metric(
                "marginal_cost",
                "Marginal Cost (MC)",
                "cost",
                "MC = ΔTC / ΔQ",
                f"₹/{inputs.unit_label}",
                "Additional cost to produce or serve one extra unit. Increases above capacity if overtime/outsourcing is triggered.",
                {"AVC": v, "capacity": cap, "Q": q},
                mc,
                assumptions=(
                    ["25% overtime/outsourcing surcharge applied because Q exceeds stated capacity."]
                    if over_capacity
                    else ["Constant unit variable cost within stated operating capacity."]
                ),
                missing_inputs=[] if v is not None else ["Variable cost per unit (₹)"],
            ),
        ]
    )

    # Cost curve schedule (SAC & LAC across 7 output points)
    cost_curve: list[dict[str, Any]] = []
    if fc is not None and v is not None and q is not None and q > 0:
        multipliers = [0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 1.8]
        for mult in multipliers:
            q_pt = max(1, round(q * mult))
            # Short-run capacity friction when exceeding 1.25x baseline or stated capacity
            capacity_limit = cap if (cap is not None and cap > 0) else q * 1.35
            over_ratio = max(0.0, (q_pt - capacity_limit) / capacity_limit)
            vc_pt = v * q_pt * (1.0 + 0.35 * (over_ratio ** 1.5))
            tc_pt = fc + vc_pt
            sac_pt = tc_pt / q_pt
            # Long-Run Average Cost (LAC) assumes plant/infra can scale at -12% overhead slope up to 1.5Q
            lac_scale_factor = 0.90 if mult >= 1.25 else 1.0
            lac_pt = ((fc * lac_scale_factor) + (v * q_pt * 0.96)) / q_pt
            mc_pt = v * (1.0 + 0.52 * over_ratio)
            cost_curve.append(
                {
                    "quantity": q_pt,
                    "fc": round(fc, 0),
                    "vc": round(vc_pt, 0),
                    "tc": round(tc_pt, 0),
                    "afc": round(fc / q_pt, 2),
                    "avc": round(vc_pt / q_pt, 2),
                    "sac": round(sac_pt, 2),
                    "lac": round(lac_pt, 2),
                    "mc": round(mc_pt, 2),
                }
            )

        lac_at_scale = cost_curve[min(4, len(cost_curve) - 1)]["lac"]
        metrics.append(
            _metric(
                "long_run_average_cost",
                "Long-Run Average Cost (LAC at 1.25× scale)",
                "cost",
                "LAC = Minimum achievable AC when fixed capacity scales",
                f"₹/{inputs.unit_label}",
                "Estimated unit cost once fixed infrastructure scales efficiently with higher volume.",
                {"baseline_AC": ac, "scale_quantity": cost_curve[min(4, len(cost_curve) - 1)]["quantity"]},
                lac_at_scale,
                assumptions=["Models 10% fixed infrastructure efficiency and 4% volume procurement savings at 1.25× scale."],
            )
        )
    else:
        metrics.append(
            _metric(
                "long_run_average_cost",
                "Short-Run & Long-Run Average Cost (SAC / LAC)",
                "cost",
                "SAC = TC(Q) / Q; LAC = envelope of scaled plants",
                f"₹/{inputs.unit_label}",
                "Requires fixed cost, variable cost per unit, and expected volume to plot SAC/LAC curves.",
                {"FC": fc, "v": v, "Q": q},
                None,
                missing_inputs=list(dict.fromkeys(cost_missing_fc + cost_missing_vc)),
            )
        )

    # 3. Contribution Margin & Break-Even Analysis
    cm = (p - v) if (p is not None and v is not None) else None
    cm_ratio = ((cm / p) * 100.0) if (cm is not None and p is not None and p > 0) else None
    cm_missing = ([] if p is not None else ["Selling price per unit (₹)"]) + (
        [] if v is not None else ["Variable cost per unit (₹)"]
    )

    metrics.append(
        _metric(
            "contribution_margin",
            "Contribution Margin per Unit",
            "market",
            "Contribution Margin = Selling Price - Variable Cost per Unit",
            f"₹/{inputs.unit_label}",
            "Gross rupee amount each unit contributes toward covering monthly fixed costs and generating profit.",
            {"selling_price": p, "variable_cost": v},
            cm,
            missing_inputs=cm_missing,
        )
    )

    bep_qty: float | None = None
    bep_rev: float | None = None
    bep_note: list[str] = []
    bep_missing = list(dict.fromkeys(cm_missing + cost_missing_fc))

    if cm is not None and fc is not None:
        if cm > 0 and p is not None:
            bep_qty = fc / cm
            bep_rev = bep_qty * p
        else:
            bep_note.append(
                "Contribution margin is zero or negative (Selling Price <= Variable Cost); break-even cannot be reached."
            )

    metrics.append(
        _metric(
            "break_even_quantity",
            "Break-Even Quantity (Monthly)",
            "market",
            "Break-even Quantity = Fixed Cost / Contribution Margin per Unit",
            f"{inputs.unit_label}s/month",
            "Minimum monthly unit volume needed so total revenue equals total cost (zero profit/loss).",
            {"FC": fc, "contribution_margin": cm},
            bep_qty,
            assumptions=bep_note,
            missing_inputs=bep_missing,
            status=("calculated" if bep_qty is not None else ("not_applicable" if cm is not None and cm <= 0 else "insufficient_data")),
        )
    )

    break_even_curve: list[dict[str, Any]] = []
    if p is not None and v is not None and fc is not None:
        anchor = bep_qty if (bep_qty and bep_qty > 0) else (q or 100.0)
        max_x = max(anchor * 1.8, (q or anchor) * 1.5, 10.0)
        steps = 6
        for i in range(steps + 1):
            u = round((max_x / steps) * i)
            break_even_curve.append(
                {
                    "units": u,
                    "revenue": round(u * p, 0),
                    "total_cost": round(fc + u * v, 0),
                    "fixed_cost": round(fc, 0),
                }
            )

    # 4. Demand, Supply & Price Elasticity Analysis
    demand_supply_curve: list[dict[str, Any]] = []
    equilibrium_price: float | None = None
    equilibrium_qty: float | None = None
    ped_value: float | None = None

    if p is not None and p > 0 and q is not None and q > 0:
        # Parametric PED calibrated by business category (B2B less elastic than B2C)
        assumed_ped = -1.15 if inputs.business_type in ("B2B", "B2B2C") else -1.55
        ped_value = assumed_ped
        # Linear demand passing through (P, Q) with slope dQ/dP = PED * (Q/P)
        slope_d = abs(assumed_ped) * (q / p)
        intercept_d = q + slope_d * p

        # Linear supply passing through (P, Q) with elasticity +1.2 above unit variable cost floor
        floor_p = v if v is not None else p * 0.4
        slope_s = max(0.01, q / max(1.0, p - floor_p * 0.5))
        intercept_s = q - slope_s * p

        equilibrium_price = round((intercept_d - intercept_s) / (slope_d + slope_s), 2)
        equilibrium_qty = round(max(0.0, intercept_d - slope_d * equilibrium_price), 1)

        for factor in (0.7, 0.85, 1.0, 1.15, 1.3):
            p_pt = round(p * factor, 2)
            qd = round(max(0.0, intercept_d - slope_d * p_pt), 1)
            qs = round(max(0.0, intercept_s + slope_s * p_pt), 1)
            demand_supply_curve.append(
                {
                    "price": p_pt,
                    "quantity_demanded": qd,
                    "quantity_supplied": qs,
                    "projected_revenue": round(p_pt * qd, 0),
                }
            )

        metrics.append(
            _metric(
                "price_elasticity",
                "Price Elasticity of Demand (PED)",
                "market",
                "PED = (%ΔQuantity Demanded) / (%ΔPrice)",
                "elasticity coefficient",
                "Measures customer volume sensitivity to price changes. |PED| > 1 means demand is price-elastic.",
                {"operating_price": p, "operating_volume": q, "business_type": inputs.business_type},
                ped_value,
                assumptions=[
                    f"Baseline benchmark elasticity ({ped_value}) applied for {inputs.business_type} demand sensitivity modeling; calibrate with A/B pricing tests."
                ],
            )
        )
        metrics.append(
            _metric(
                "market_equilibrium",
                "Modelled Equilibrium Price & Volume",
                "market",
                "Qd(P*) = Qs(P*)",
                f"₹/{inputs.unit_label}",
                "Indicative price point where modelled buyer demand matches sustainable supplier capacity.",
                {"demand_intercept": round(intercept_d, 1), "supply_slope": round(slope_s, 3)},
                equilibrium_price,
                assumptions=["Derived from parametric linear demand/supply curves anchored to your submitted operating point."],
            )
        )
    else:
        missing_ds = ([] if p and p > 0 else ["Selling price per unit (₹)"]) + (
            [] if q and q > 0 else [f"Expected monthly {inputs.unit_label} volume"]
        )
        metrics.append(
            _metric(
                "price_elasticity",
                "Demand, Supply & Price Elasticity",
                "market",
                "PED = (%ΔQ) / (%ΔP)",
                "elasticity",
                "Requires selling price and expected monthly volume to model demand elasticity and equilibrium.",
                {"P": p, "Q": q},
                None,
                missing_inputs=missing_ds,
            )
        )

    return {
        "unit_label": inputs.unit_label,
        "production_relevant": production_relevant,
        "metrics": metrics,
        "summary": {
            "fixed_cost_monthly_inr": round(fc, 2) if fc is not None else None,
            "variable_cost_per_unit_inr": round(v, 2) if v is not None else None,
            "average_cost_per_unit_inr": round(ac, 2) if ac is not None else None,
            "marginal_cost_per_unit_inr": round(mc, 2) if mc is not None else None,
            "contribution_margin_inr": round(cm, 2) if cm is not None else None,
            "contribution_margin_ratio_pct": round(cm_ratio, 1) if cm_ratio is not None else None,
            "break_even_quantity": round(bep_qty, 1) if bep_qty is not None else None,
            "break_even_revenue_inr": round(bep_rev, 2) if bep_rev is not None else None,
            "equilibrium_price_inr": equilibrium_price,
            "equilibrium_quantity": equilibrium_qty,
            "price_elasticity": ped_value,
        },
        "charts": {
            "production_schedule": production_schedule,
            "cost_curve": cost_curve,
            "break_even_curve": break_even_curve,
            "demand_supply_curve": demand_supply_curve,
        },
    }

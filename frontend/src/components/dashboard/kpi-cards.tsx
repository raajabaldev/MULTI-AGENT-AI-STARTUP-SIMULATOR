"use client";

import {
  ArrowDownRight,
  ArrowUpRight,
  Gauge,
  IndianRupee,
  Landmark,
  Minus,
  Timer,
} from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";
import { ProvenanceBadge } from "@/components/shared/provenance-badge";
import { formatCurrency, type DisplayCurrency, cn } from "@/lib/utils";
import type { EvaluationBundle } from "@/types/ventureboard";

export function KpiCards({
  evaluation,
  displayCurrency,
}: {
  evaluation: EvaluationBundle;
  displayCurrency: DisplayCurrency;
}) {
  const { startup, feasibility, financials } = evaluation;
  const fin = financials.summary;
  const isDemo = startup.is_demo;

  const scoreText =
    feasibility.overall_score !== null ? `${feasibility.overall_score} / 100` : "Insufficient data";
  const scoreSentiment =
    feasibility.overall_score === null
      ? "warning"
      : feasibility.overall_score >= 70
        ? "positive"
        : feasibility.overall_score >= 55
          ? "warning"
          : "negative";

  const revText =
    fin.annual_revenue_inr !== null
      ? formatCurrency(fin.annual_revenue_inr, true, displayCurrency)
      : "Insufficient data";

  const capitalText =
    fin.recommended_capital_inr !== null
      ? formatCurrency(fin.recommended_capital_inr, true, displayCurrency)
      : fin.available_capital_inr !== null
        ? formatCurrency(fin.available_capital_inr, true, displayCurrency)
        : "Insufficient data";

  const runwayText =
    typeof fin.cash_runway_months === "number"
      ? `${fin.cash_runway_months} months`
      : typeof fin.cash_runway_months === "string"
        ? "Self-sustaining"
        : "Insufficient data";

  const cards = [
    {
      id: "feasibility",
      label: "Overall Feasibility Score",
      value: scoreText,
      sublabel: `${feasibility.evaluated_pillars_count}/${feasibility.total_pillars_count} pillars evaluated · ${feasibility.confidence_level} confidence`,
      delta:
        feasibility.overall_score !== null
          ? `Evidence quality ${feasibility.evidence_quality_pct}%`
          : "Complete questionnaire to score",
      trend: feasibility.overall_score !== null && feasibility.overall_score >= 65 ? "up" : "neutral",
      sentiment: scoreSentiment as "positive" | "warning" | "negative" | "neutral",
      context: feasibility.verdict,
      provenance: isDemo ? ("demo_data" as const) : ("calculated" as const),
      icon: Gauge,
    },
    {
      id: "revenue",
      label: "Projected Annual Revenue",
      value: revText,
      sublabel:
        fin.monthly_revenue_inr !== null
          ? `${formatCurrency(fin.monthly_revenue_inr, false, displayCurrency)} / month target run-rate`
          : "Requires price & volume inputs",
      delta:
        fin.gross_margin_pct !== null
          ? `Gross margin ${fin.gross_margin_pct}%`
          : "Margin awaiting cost inputs",
      trend: fin.gross_margin_pct !== null && fin.gross_margin_pct >= 40 ? "up" : "neutral",
      sentiment:
        fin.gross_margin_pct === null
          ? ("neutral" as const)
          : fin.gross_margin_pct >= 45
            ? ("positive" as const)
            : fin.gross_margin_pct > 0
              ? ("warning" as const)
              : ("negative" as const),
      context:
        fin.mrr_inr !== null
          ? `ARR ${formatCurrency(fin.arr_inr, true, displayCurrency)} · Net margin ${fin.net_margin_pct ?? "—"}%`
          : `Net operating margin: ${fin.net_margin_pct !== null ? `${fin.net_margin_pct}%` : "Insufficient data"}`,
      provenance: isDemo ? ("demo_data" as const) : ("calculated" as const),
      icon: IndianRupee,
    },
    {
      id: "capital",
      label: "Total Capital Required",
      value: capitalText,
      sublabel:
        fin.available_capital_inr !== null
          ? `Available: ${formatCurrency(fin.available_capital_inr, true, displayCurrency)}`
          : "Available capital not entered",
      delta:
        fin.capital_gap_inr !== null
          ? fin.capital_gap_inr >= 0
            ? `Surplus ${formatCurrency(fin.capital_gap_inr, true, displayCurrency)}`
            : `Gap ${formatCurrency(Math.abs(fin.capital_gap_inr), true, displayCurrency)}`
          : "Capital adequacy pending",
      trend:
        fin.capital_gap_inr === null ? "neutral" : fin.capital_gap_inr >= 0 ? "up" : "down",
      sentiment:
        fin.capital_gap_inr === null
          ? ("neutral" as const)
          : fin.capital_gap_inr >= 0
            ? ("positive" as const)
            : ("negative" as const),
      context:
        fin.initial_investment_inr !== null
          ? `Includes upfront CapEx of ${formatCurrency(fin.initial_investment_inr, true, displayCurrency)}.`
          : "Enter upfront setup/machinery/dev cost in questionnaire.",
      provenance: isDemo ? ("demo_data" as const) : ("calculated" as const),
      icon: Landmark,
    },
    {
      id: "runway",
      label: "Break-Even & Cash Runway",
      value: runwayText,
      sublabel:
        fin.break_even_month !== null
          ? `Cumulative break-even at Month ${fin.break_even_month}`
          : "Cumulative break-even > 24M or pending",
      delta:
        fin.burn_rate_monthly_inr !== null
          ? fin.burn_rate_monthly_inr > 0
            ? `Burn ${formatCurrency(fin.burn_rate_monthly_inr, true, displayCurrency)}/mo`
            : "Zero net cash burn"
          : "Burn pending revenue/cost",
      trend:
        typeof fin.cash_runway_months === "string" || (typeof fin.cash_runway_months === "number" && fin.cash_runway_months >= 12)
          ? "up"
          : typeof fin.cash_runway_months === "number" && fin.cash_runway_months < 6
            ? "down"
            : "neutral",
      sentiment:
        typeof fin.cash_runway_months === "string" || (typeof fin.cash_runway_months === "number" && fin.cash_runway_months >= 12)
          ? ("positive" as const)
          : typeof fin.cash_runway_months === "number" && fin.cash_runway_months < 6
            ? ("negative" as const)
            : ("warning" as const),
      context:
        fin.break_even_units_monthly !== null
          ? `Monthly BEP: ${fin.break_even_units_monthly} ${evaluation.economics.unit_label}s/mo.`
          : "Requires fixed costs and positive unit contribution margin.",
      provenance: isDemo ? ("demo_data" as const) : ("calculated" as const),
      icon: Timer,
    },
  ];

  const sentimentStyles = {
    positive: "text-[#26865B] bg-[#26865B]/10",
    warning: "text-[#9A6E1B] bg-[#D69E36]/15",
    negative: "text-[#C74747] bg-[#C74747]/10",
    neutral: "text-[#666666] bg-[#F3F6F8]",
  };

  return (
    <section
      aria-label="Key feasibility and financial metrics"
      className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4"
    >
      {cards.map((metric) => {
        const Icon = metric.icon;
        const TrendIcon =
          metric.trend === "up"
            ? ArrowUpRight
            : metric.trend === "down"
              ? ArrowDownRight
              : Minus;

        return (
          <Card key={metric.id} className="hover:shadow-[0_2px_8px_rgba(16,24,40,0.06)]">
            <CardContent className="p-5">
              <div className="flex items-start justify-between gap-2">
                <span className="text-xs font-medium text-[#666666]">{metric.label}</span>
                <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-md border border-[#E2E8F0] bg-[#F8FAFC] text-[#0A66C2]">
                  <Icon className="h-4 w-4" />
                </div>
              </div>

              <div className="mt-2.5 flex items-baseline justify-between gap-2">
                <div className="text-xl font-semibold tracking-tight text-[#191919] tabular-nums">
                  {metric.value}
                </div>
                <ProvenanceBadge source={metric.provenance} />
              </div>

              <div className="mt-1 text-[11.5px] text-[#666666]">{metric.sublabel}</div>

              <div className="mt-3 flex items-center gap-1.5">
                <span
                  className={cn(
                    "inline-flex items-center gap-0.5 rounded px-1.5 py-0.5 text-[11px] font-medium tabular-nums",
                    sentimentStyles[metric.sentiment]
                  )}
                >
                  <TrendIcon className="h-3 w-3" />
                  {metric.delta}
                </span>
              </div>

              <p className="mt-2.5 border-t border-[#EDF1F5] pt-2.5 text-[11.5px] leading-relaxed text-[#666666]">
                {metric.context}
              </p>
            </CardContent>
          </Card>
        );
      })}
    </section>
  );
}

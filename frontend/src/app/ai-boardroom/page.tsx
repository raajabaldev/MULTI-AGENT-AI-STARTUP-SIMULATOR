"use client";

import { CheckCircle2, ShieldAlert, UserCheck } from "lucide-react";
import { useWorkspace } from "@/components/layout/app-shell";
import { EmptyStartupState } from "@/components/shared/empty-startup-state";
import { formatCurrency } from "@/lib/utils";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";

export default function AiBoardroomPage() {
  const { activeEvaluation, displayCurrency } = useWorkspace();

  if (!activeEvaluation) {
    return (
      <EmptyStartupState
        title="Executive Advisory & Entrepreneur Responsibilities"
        message="Submit a startup evaluation to review model-specific entrepreneurial duties, strengths, risks, and specialist focus areas."
      />
    );
  }

  const { startup, feasibility, financials, economics } = activeEvaluation;

  const specialistCards = [
    {
      role: "Strategy & Feasibility Lead",
      finding: feasibility.verdict,
      status: feasibility.overall_score !== null ? `${feasibility.overall_score}/100` : "Needs Data",
    },
    {
      role: "Financial Analyst",
      finding:
        financials.summary.net_profit_monthly_inr !== null
          ? `Steady monthly net profit: ${formatCurrency(financials.summary.net_profit_monthly_inr, false, displayCurrency)}. Break-even volume: ${economics.summary.break_even_quantity ?? "N/A"} ${economics.unit_label}s/mo.`
          : "Requires revenue, fixed cost, and variable cost inputs to evaluate profitability.",
      status: financials.summary.gross_margin_pct !== null ? `${financials.summary.gross_margin_pct}% GM` : "Pending",
    },
    {
      role: "Marketing & Growth",
      finding:
        financials.summary.ltv_cac_ratio !== null
          ? `LTV:CAC ratio is ${financials.summary.ltv_cac_ratio}× (CAC ${formatCurrency(financials.summary.cac_inr, false, displayCurrency)} vs LTV ${formatCurrency(financials.summary.ltv_inr, false, displayCurrency)}).`
          : "Customer acquisition cost or retention/churn input is currently missing.",
      status: financials.summary.ltv_cac_ratio !== null ? `${financials.summary.ltv_cac_ratio}× LTV:CAC` : "Pending",
    },
    {
      role: "Risk Analyst",
      finding:
        feasibility.warnings.length > 0
          ? feasibility.warnings.join(" ")
          : "No acute liquidity or capacity warnings detected from current inputs.",
      status: `${feasibility.warnings.length} Warnings`,
    },
  ];

  return (
    <div className="space-y-6">
      <div>
        <div className="flex flex-wrap items-center gap-2">
          <h1 className="text-xl font-semibold tracking-tight text-[#191919]">
            Boardroom Review &amp; Founder Responsibilities
          </h1>
          <Badge variant="outline">Deterministic Advisory (Pre-LLM)</Badge>
        </div>
        <p className="mt-1 text-xs text-[#666666]">
          Structured multi-perspective synthesis derived from{" "}
          <strong>{startup.startup_name}</strong>&apos;s calculated indicators. Multi-agent LLM
          debate activates once LLM API credentials are integrated in a later phase.
        </p>
      </div>

      <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
        {specialistCards.map((card) => (
          <Card key={card.role}>
            <CardHeader className="border-b border-[#EDF1F5] pb-3">
              <div className="flex items-center justify-between gap-2">
                <CardTitle>{card.role}</CardTitle>
                <Badge variant="primary">{card.status}</Badge>
              </div>
            </CardHeader>
            <CardContent className="pt-3 text-xs leading-relaxed text-[#191919]">
              {card.finding}
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Entrepreneurial Responsibilities */}
      <Card>
        <CardHeader className="border-b border-[#EDF1F5] pb-3">
          <div className="flex items-center gap-2">
            <UserCheck className="h-4 w-4 text-[#0A66C2]" />
            <CardTitle>Entrepreneurial Responsibilities ({startup.business_model})</CardTitle>
          </div>
          <CardDescription>
            Key operational, financial, and compliance duties the founder must execute
          </CardDescription>
        </CardHeader>
        <CardContent className="pt-4 space-y-2">
          {feasibility.entrepreneur_responsibilities.map((resp) => (
            <div
              key={resp}
              className="flex items-start gap-2 rounded-md border border-[#EDF1F5] bg-[#F8FAFC] px-3 py-2 text-xs text-[#191919]"
            >
              <CheckCircle2 className="mt-0.5 h-3.5 w-3.5 shrink-0 text-[#26865B]" />
              <span>{resp}</span>
            </div>
          ))}
        </CardContent>
      </Card>

      {feasibility.missing_information.length > 0 && (
        <Card>
          <CardHeader className="border-b border-[#EDF1F5] pb-3">
            <div className="flex items-center gap-2">
              <ShieldAlert className="h-4 w-4 text-[#D69E36]" />
              <CardTitle>Unresolved Information Gaps</CardTitle>
            </div>
          </CardHeader>
          <CardContent className="pt-3 text-xs text-[#7C5811] space-y-1">
            {feasibility.missing_information.map((m) => (
              <div key={m}>• {m}</div>
            ))}
          </CardContent>
        </Card>
      )}
    </div>
  );
}

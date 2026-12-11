"use client";

import { Download, FileJson, Printer } from "lucide-react";
import { useWorkspace } from "@/components/layout/app-shell";
import { EmptyStartupState } from "@/components/shared/empty-startup-state";
import { formatCurrency } from "@/lib/utils";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Progress } from "@/components/ui/progress";

export default function ReportsPage() {
  const { activeEvaluation, displayCurrency } = useWorkspace();

  if (!activeEvaluation) {
    return (
      <EmptyStartupState
        title="Feasibility Assessment & Reports"
        message="Submit a startup idea and complete its evaluation to generate a transparent feasibility report and exportable dossier."
      />
    );
  }

  const { startup, classification, feasibility, financials, economics, versions } = activeEvaluation;

  const downloadFile = (filename: string, content: string, mime: string) => {
    const blob = new Blob([content], { type: mime });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleDownloadMarkdown = () => {
    const s = financials.summary;
    const lines = [
      `# VentureBoard Feasibility Assessment Report (v${startup.current_version})`,
      `## ${startup.startup_name}`,
      `- **Stage:** ${startup.startup_stage} (${startup.assessment_mode} mode)`,
      `- **Industry:** ${startup.industry}`,
      `- **Customer Relationships:** ${classification.customer_relationships.join(", ")}`,
      `- **Operating Models:** ${classification.operating_models.join(", ")}`,
      `- **Revenue Models:** ${classification.revenue_models.join(", ")}`,
      `- **Distribution Channels:** ${classification.distribution_channels.join(", ")}`,
      `- **Sourcing / Fulfilment:** ${classification.sourcing_fulfilment_models.join(", ")}`,
      `- **Geography:** ${startup.target_city_market}, ${startup.state_region}, ${startup.country}`,
      `- **Target Customer:** ${startup.target_customer_segment}`,
      `- **Available Capital:** ${formatCurrency(startup.available_capital_inr, false, displayCurrency)}`,
      ``,
      `## Overall Feasibility Verdict`,
      `- **Overall Score:** ${feasibility.overall_score !== null ? `${feasibility.overall_score} / 100` : "Insufficient information"}`,
      `- **Confidence / Evidence Quality:** ${feasibility.confidence_level} (${feasibility.evidence_quality_pct}%)`,
      `- **Verdict:** ${feasibility.verdict}`,
      ``,
      `## Pillar Breakdown`,
      ...feasibility.pillars.map(
        (p) =>
          `- **${p.name} (${p.weight_pct}%):** ${p.score !== null ? `${p.score}/100` : "Insufficient information"} — ${p.explanation}`
      ),
      ``,
      `## Key Financial Indicators (INR)`,
      `- **Annualized Revenue:** ${formatCurrency(s.annual_revenue_inr, false, displayCurrency)}`,
      `- **Monthly Fixed Expenses:** ${formatCurrency(s.monthly_fixed_cost_inr, false, displayCurrency)}`,
      `- **Monthly Net Profit (Steady):** ${formatCurrency(s.net_profit_monthly_inr, false, displayCurrency)}`,
      `- **Break-Even Volume:** ${s.break_even_units_monthly ?? "Insufficient data"} ${economics.unit_label}s/month`,
      `- **Monthly Burn Rate:** ${formatCurrency(s.burn_rate_monthly_inr, false, displayCurrency)}`,
      `- **Cash Runway:** ${s.cash_runway_months ?? "Insufficient data"}`,
      `- **CAC / LTV:** ${formatCurrency(s.cac_inr, false, displayCurrency)} / ${formatCurrency(s.ltv_inr, false, displayCurrency)}`,
      `- **24-Month NPV / IRR:** ${formatCurrency(s.npv_inr, false, displayCurrency)} / ${s.irr_pct ?? "Insufficient data"}%`,
      ``,
      `## Positive Factors`,
      ...(feasibility.positive_factors.length ? feasibility.positive_factors.map((x) => `- ${x}`) : ["- None confirmed"]),
      ``,
      `## Negative Factors & Risks`,
      ...(feasibility.negative_factors.length ? feasibility.negative_factors.map((x) => `- ${x}`) : ["- None flagged"]),
      ``,
      `## Missing Information`,
      ...(feasibility.missing_information.length ? feasibility.missing_information.map((x) => `- ${x}`) : ["- None"]),
      ``,
      `## Recommended Actions`,
      ...feasibility.recommended_actions.map((x) => `- ${x}`),
    ];
    downloadFile(
      `${startup.startup_name.toLowerCase().replace(/\s+/g, "-")}-feasibility-report.md`,
      lines.join("\n"),
      "text/markdown;charset=utf-8"
    );
  };

  const handleDownloadJson = () => {
    downloadFile(
      `${startup.startup_name.toLowerCase().replace(/\s+/g, "-")}-evaluation.json`,
      JSON.stringify(activeEvaluation, null, 2),
      "application/json"
    );
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-xl font-semibold tracking-tight text-[#191919]">
              Feasibility Assessment &amp; Exportable Dossier
            </h1>
            <Badge
              variant={feasibility.overall_score !== null ? "positive" : "warning"}
            >
              {feasibility.overall_score !== null
                ? `${feasibility.overall_score} / 100`
                : "Insufficient Information"}
            </Badge>
            <Badge variant="outline">
              Version {startup.current_version} ({versions.length} saved)
            </Badge>
          </div>
          <p className="mt-1 text-xs text-[#666666]">{feasibility.verdict}</p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <Button type="button" size="sm" onClick={handleDownloadMarkdown}>
            <Download className="h-3.5 w-3.5" />
            Download Report (.md)
          </Button>
          <Button type="button" size="sm" variant="secondary" onClick={handleDownloadJson}>
            <FileJson className="h-3.5 w-3.5" />
            Export Raw Data (.json)
          </Button>
          <Button
            type="button"
            size="sm"
            variant="secondary"
            onClick={() => window.print()}
          >
            <Printer className="h-3.5 w-3.5" />
            Print / Save PDF
          </Button>
        </div>
      </div>

      {/* 6-Pillar Detailed Evaluation */}
      <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
        {feasibility.pillars.map((pillar) => {
          const barColor =
            pillar.score === null
              ? "#CBD5E1"
              : pillar.score >= 70
                ? "#26865B"
                : pillar.score >= 55
                  ? "#D69E36"
                  : "#C74747";
          return (
            <Card key={pillar.key}>
              <CardHeader className="border-b border-[#EDF1F5] pb-3">
                <div className="flex items-center justify-between gap-2">
                  <CardTitle>
                    {pillar.name} ({pillar.weight_pct}% weight)
                  </CardTitle>
                  <Badge variant={pillar.score !== null ? "primary" : "warning"}>
                    {pillar.score !== null ? `${pillar.score} / 100` : "Insufficient info"}
                  </Badge>
                </div>
                <CardDescription>{pillar.explanation}</CardDescription>
              </CardHeader>
              <CardContent className="pt-3 space-y-2.5 text-xs">
                <Progress value={pillar.score ?? 0} indicatorColor={barColor} />
                {pillar.positive_factors.length > 0 && (
                  <div className="text-[#26865B]">
                    <strong>Strengths:</strong> {pillar.positive_factors.join(" · ")}
                  </div>
                )}
                {pillar.negative_factors.length > 0 && (
                  <div className="text-[#C74747]">
                    <strong>Concerns:</strong> {pillar.negative_factors.join(" · ")}
                  </div>
                )}
                {pillar.missing_inputs.length > 0 && (
                  <div className="text-[#9A6E1B]">
                    <strong>Missing inputs:</strong> {pillar.missing_inputs.join(", ")}
                  </div>
                )}
              </CardContent>
            </Card>
          );
        })}
      </div>
    </div>
  );
}

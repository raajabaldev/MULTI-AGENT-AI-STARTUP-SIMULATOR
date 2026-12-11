"use client";

import Link from "next/link";
import { ClipboardEdit, FlaskConical, Plus, SlidersHorizontal } from "lucide-react";
import { useWorkspace } from "@/components/layout/app-shell";
import { EmptyStartupState } from "@/components/shared/empty-startup-state";
import { KpiCards } from "@/components/dashboard/kpi-cards";
import { AnalyticsCharts } from "@/components/dashboard/analytics-charts";
import { IntelligenceGrid } from "@/components/dashboard/intelligence-grid";
import { InsightsSection } from "@/components/dashboard/insights-section";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";

export default function OverviewDashboardPage() {
  const {
    startups,
    activeEvaluation,
    loading,
    searchQuery,
    displayCurrency,
    selectStartup,
  } = useWorkspace();

  if (loading && !activeEvaluation) {
    return (
      <div className="rounded-lg border border-[#E2E8F0] bg-white p-8 text-center text-xs text-[#666666]">
        Loading VentureBoard workspace...
      </div>
    );
  }

  if (!activeEvaluation || startups.length === 0) {
    return (
      <div className="space-y-4">
        <div>
          <h1 className="text-xl font-semibold tracking-tight text-[#191919]">
            Executive Feasibility Overview
          </h1>
          <p className="mt-0.5 text-xs text-[#666666]">
            Startup feasibility assessment and business discovery platform (INR / en-IN)
          </p>
        </div>
        <EmptyStartupState />
      </div>
    );
  }

  const { startup, classification, questionnaire_summary } = activeEvaluation;

  return (
    <div className="space-y-6">
      {startup.is_demo && (
        <div className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-[#D69E36]/35 bg-[#FFFBEB] px-4 py-2.5 text-xs text-[#7C5811]">
          <div className="flex items-center gap-2">
            <FlaskConical className="h-4 w-4 shrink-0 text-[#D69E36]" />
            <span>
              <strong>Isolated Demo Dataset Active:</strong> Viewing optional{" "}
              <em>{startup.startup_name}</em> benchmark in INR. Click{" "}
              <strong>New Evaluation</strong> to evaluate your own startup idea.
            </span>
          </div>
          <Badge variant="warning">Demo Case</Badge>
        </div>
      )}

      {/* Page Header & 5-D Classification Summary */}
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div className="space-y-1.5">
          <div className="flex flex-wrap items-center gap-2">
            <h1 className="text-xl font-semibold tracking-tight text-[#191919]">
              {startup.startup_name}
            </h1>
            <Badge variant="outline">{startup.startup_stage}</Badge>
            <Badge variant="outline">v{startup.current_version}</Badge>
            {classification.customer_relationships.map((c) => (
              <Badge key={c} variant="primary">
                {c}
              </Badge>
            ))}
            {classification.operating_models.slice(0, 2).map((m) => (
              <Badge key={m} variant="default">
                {m}
              </Badge>
            ))}
          </div>
          <p className="text-xs text-[#666666]">
            {startup.industry} · {startup.target_city_market} ({startup.country}) · Channels:{" "}
            {classification.distribution_channels.slice(0, 2).join(", ")} · Sourcing:{" "}
            {classification.sourcing_fulfilment_models.slice(0, 2).join(", ")}
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <Link href={`/evaluations/${startup.id}`}>
            <Button variant="secondary" size="sm">
              <ClipboardEdit className="h-3.5 w-3.5" />
              Discovery Interview
            </Button>
          </Link>
          <Link href="/scenario-simulator">
            <Button variant="secondary" size="sm">
              <SlidersHorizontal className="h-3.5 w-3.5" />
              Scenario Simulator
            </Button>
          </Link>
          <Link href="/evaluations/new">
            <Button size="sm">
              <Plus className="h-3.5 w-3.5" />
              New Evaluation
            </Button>
          </Link>
        </div>
      </div>

      {/* Three Independent Indicators Strip */}
      <Card>
        <CardContent className="grid grid-cols-1 gap-4 py-3 px-4 sm:grid-cols-3 text-xs">
          <div className="flex items-center justify-between sm:border-r sm:border-[#EDF1F5] sm:pr-4">
            <span className="text-[#666666]">Information Completeness</span>
            <span className="font-semibold tabular-nums text-[#191919]">
              {questionnaire_summary.information_completeness_pct}% (
              {questionnaire_summary.answered_count}/{questionnaire_summary.total_questions})
            </span>
          </div>
          <div className="flex items-center justify-between sm:border-r sm:border-[#EDF1F5] sm:pr-4">
            <span className="text-[#666666]">Evidence Quality</span>
            <span className="font-semibold tabular-nums text-[#26865B]">
              {questionnaire_summary.evidence_quality_pct}%
            </span>
          </div>
          <div className="flex items-center justify-between">
            <span className="text-[#666666]">Research / Benchmark Coverage</span>
            <span className="font-semibold tabular-nums text-[#0A66C2]">
              {questionnaire_summary.research_coverage_pct}%
            </span>
          </div>
        </CardContent>
      </Card>

      {/* Section 1: 4 Primary KPI Metric Cards */}
      <KpiCards evaluation={activeEvaluation} displayCurrency={displayCurrency} />

      {/* Section 2: Revenue vs Expenses & Cost Distribution */}
      <AnalyticsCharts evaluation={activeEvaluation} displayCurrency={displayCurrency} />

      {/* Section 3: Feasibility Breakdown, Cash Flow, Break-Even */}
      <IntelligenceGrid evaluation={activeEvaluation} displayCurrency={displayCurrency} />

      {/* Section 4: Diagnostic Insights & Stored Evaluations */}
      <InsightsSection
        evaluation={activeEvaluation}
        startups={startups}
        searchQuery={searchQuery}
        displayCurrency={displayCurrency}
        onSelectStartup={(id) => void selectStartup(id)}
      />
    </div>
  );
}

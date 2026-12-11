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
            Startup feasibility assessment and financial intelligence workspace (INR / en-IN)
          </p>
        </div>
        <EmptyStartupState />
      </div>
    );
  }

  const { startup, questionnaire_summary } = activeEvaluation;

  return (
    <div className="space-y-6">
      {/* Isolated Demo Notice ONLY when user explicitly loaded the Demo Case */}
      {startup.is_demo && (
        <div className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-[#D69E36]/35 bg-[#FFFBEB] px-4 py-2.5 text-xs text-[#7C5811]">
          <div className="flex items-center gap-2">
            <FlaskConical className="h-4 w-4 shrink-0 text-[#D69E36]" />
            <span>
              <strong>Isolated Demo Dataset Active:</strong> You are viewing the optional{" "}
              <em>{startup.startup_name}</em> benchmark in INR. Submit your own business idea via{" "}
              <strong>New Evaluation</strong> to run a real assessment.
            </span>
          </div>
          <Badge variant="warning">Demo Case</Badge>
        </div>
      )}

      {/* Page Header */}
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <div className="flex flex-wrap items-center gap-2">
            <h1 className="text-xl font-semibold tracking-tight text-[#191919]">
              {startup.startup_name}
            </h1>
            <Badge variant="outline">{startup.business_type}</Badge>
            <Badge variant="primary">{startup.business_model}</Badge>
            <Badge variant={questionnaire_summary.missing_required_count === 0 ? "positive" : "warning"}>
              {questionnaire_summary.completion_pct}% Questionnaire Complete
            </Badge>
          </div>
          <p className="mt-1 text-xs text-[#666666]">
            {startup.industry} · {startup.target_city_market}, {startup.state_region} ({startup.country}) ·{" "}
            Target: {startup.target_customer_segment}
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <Link href={`/evaluations/${startup.id}`}>
            <Button variant="secondary" size="sm">
              <ClipboardEdit className="h-3.5 w-3.5" />
              Edit Questionnaire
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

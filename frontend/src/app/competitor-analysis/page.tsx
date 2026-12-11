"use client";

import Link from "next/link";
import { ClipboardEdit, Swords } from "lucide-react";
import { useWorkspace } from "@/components/layout/app-shell";
import { EmptyStartupState } from "@/components/shared/empty-startup-state";
import { ProvenanceBadge } from "@/components/shared/provenance-badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";

export default function CompetitorAnalysisPage() {
  const { activeEvaluation } = useWorkspace();

  if (!activeEvaluation) {
    return (
      <EmptyStartupState
        title="Competitor Analysis"
        message="Submit a startup idea and answer the market & competition questions to evaluate competitive intensity and differentiation."
      />
    );
  }

  const { startup, feasibility } = activeEvaluation;
  const compCount = startup.questionnaire_answers?.competitor_count;
  const diffScore = startup.questionnaire_answers?.differentiation_strength;
  const compPillar = feasibility.pillars.find((p) => p.key === "competitive");

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-xl font-semibold tracking-tight text-[#191919]">
              Competitor Analysis — {startup.startup_name}
            </h1>
            <Badge variant="outline">{startup.industry}</Badge>
          </div>
          <p className="mt-1 text-xs text-[#666666]">
            Competitive density and defensibility analysis derived strictly from your submitted
            inputs.
          </p>
        </div>

        <Link href={`/evaluations/${startup.id}`}>
          <Button variant="secondary" size="sm">
            <ClipboardEdit className="h-3.5 w-3.5" />
            Update Competition Inputs
          </Button>
        </Link>
      </div>

      <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
        <Card>
          <CardHeader className="pb-2">
            <div className="flex items-center justify-between">
              <CardTitle>Direct Competitors Identified</CardTitle>
              <ProvenanceBadge source="user_input" />
            </div>
          </CardHeader>
          <CardContent>
            <div className="text-xl font-semibold tabular-nums text-[#191919]">
              {compCount && !compCount.is_unknown && compCount.value !== null
                ? String(compCount.value)
                : "Not provided"}
            </div>
            <p className="mt-1 text-xs text-[#666666]">
              Count of direct competitors in {startup.target_city_market}.
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-2">
            <div className="flex items-center justify-between">
              <CardTitle>Differentiation Strength</CardTitle>
              <ProvenanceBadge source="user_input" />
            </div>
          </CardHeader>
          <CardContent>
            <div className="text-xl font-semibold tabular-nums text-[#191919]">
              {diffScore && !diffScore.is_unknown && diffScore.value
                ? `${diffScore.value} / 5`
                : "Not provided"}
            </div>
            <p className="mt-1 text-xs text-[#666666]">
              Self-assessed moat across pricing, quality, speed, or IP.
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-2">
            <div className="flex items-center justify-between">
              <CardTitle>Competitive Feasibility</CardTitle>
              <ProvenanceBadge source="calculated" />
            </div>
          </CardHeader>
          <CardContent>
            <div className="text-xl font-semibold tabular-nums text-[#191919]">
              {compPillar?.score !== null && compPillar?.score !== undefined
                ? `${compPillar.score} / 100`
                : "Insufficient info"}
            </div>
            <p className="mt-1 text-xs text-[#666666]">{compPillar?.explanation}</p>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader className="border-b border-[#EDF1F5] pb-3">
          <div className="flex items-center gap-2">
            <Swords className="h-4 w-4 text-[#0A66C2]" />
            <CardTitle>Competitive Findings &amp; Strategic Guardrails</CardTitle>
          </div>
          <CardDescription>
            Zero fabricated competitor market shares — findings reflect your verified inputs only
          </CardDescription>
        </CardHeader>
        <CardContent className="pt-4 space-y-2 text-xs text-[#191919]">
          {compPillar?.positive_factors.map((f) => (
            <div key={f} className="rounded bg-[#26865B]/10 px-3 py-2 text-[#26865B]">
              <strong>Positive:</strong> {f}
            </div>
          ))}
          {compPillar?.negative_factors.map((f) => (
            <div key={f} className="rounded bg-[#C74747]/10 px-3 py-2 text-[#C74747]">
              <strong>Risk:</strong> {f}
            </div>
          ))}
          {compPillar?.missing_inputs.length ? (
            <div className="rounded bg-[#FFFBEB] px-3 py-2 text-[#7C5811]">
              <strong>Missing Inputs:</strong> {compPillar.missing_inputs.join(", ")}
            </div>
          ) : null}
        </CardContent>
      </Card>
    </div>
  );
}

"use client";

import Link from "next/link";
import { Globe2, ClipboardEdit } from "lucide-react";
import { useWorkspace } from "@/components/layout/app-shell";
import { EmptyStartupState } from "@/components/shared/empty-startup-state";
import { ProvenanceBadge } from "@/components/shared/provenance-badge";
import { formatCurrency } from "@/lib/utils";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";

export default function MarketIntelligencePage() {
  const { activeEvaluation, displayCurrency } = useWorkspace();

  if (!activeEvaluation) {
    return (
      <EmptyStartupState
        title="Market Intelligence"
        message="Submit a startup idea to view your target market geography, customer segmentation, and demand analysis."
      />
    );
  }

  const { startup, financials, economics, feasibility } = activeEvaluation;
  const tamEntry = startup.questionnaire_answers?.estimated_tam_inr;
  const tamVal =
    tamEntry && !tamEntry.is_unknown && tamEntry.value ? Number(tamEntry.value) : null;
  const marketPillar = feasibility.pillars.find((p) => p.key === "market");

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-xl font-semibold tracking-tight text-[#191919]">
              Market Intelligence — {startup.startup_name}
            </h1>
            <Badge variant="outline">{startup.country}</Badge>
          </div>
          <p className="mt-1 text-xs text-[#666666]">
            Target market profile, customer segment, and demand elasticity based strictly on your
            submitted inputs (external web RAG research will attach in the RAG phase).
          </p>
        </div>
        <Link href={`/evaluations/${startup.id}`}>
          <Button variant="secondary" size="sm">
            <ClipboardEdit className="h-3.5 w-3.5" />
            Update Market Inputs
          </Button>
        </Link>
      </div>

      <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
        <Card>
          <CardHeader className="pb-2">
            <div className="flex items-center justify-between">
              <CardTitle>Target Geography</CardTitle>
              <ProvenanceBadge source="user_input" />
            </div>
          </CardHeader>
          <CardContent className="text-xs space-y-1 text-[#666666]">
            <div className="text-sm font-semibold text-[#191919]">
              {startup.target_city_market}, {startup.state_region}
            </div>
            <div>Country: {startup.country}</div>
            <div>Segment: {startup.target_customer_segment}</div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-2">
            <div className="flex items-center justify-between">
              <CardTitle>Estimated Annual Market (TAM)</CardTitle>
              <ProvenanceBadge source="user_input" />
            </div>
          </CardHeader>
          <CardContent className="text-xs space-y-1 text-[#666666]">
            <div className="text-lg font-semibold text-[#191919] tabular-nums">
              {tamVal !== null ? formatCurrency(tamVal, true, displayCurrency) : "Not yet provided"}
            </div>
            <div>
              {financials.summary.annual_revenue_inr !== null && tamVal
                ? `Year-1 revenue target represents ${((financials.summary.annual_revenue_inr / tamVal) * 100).toFixed(2)}% of stated market.`
                : "Enter estimated annual market size in the questionnaire to compute target share."}
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-2">
            <div className="flex items-center justify-between">
              <CardTitle>Market Feasibility Score</CardTitle>
              <ProvenanceBadge source="calculated" />
            </div>
          </CardHeader>
          <CardContent className="text-xs space-y-1 text-[#666666]">
            <div className="text-lg font-semibold text-[#191919] tabular-nums">
              {marketPillar?.score !== null && marketPillar?.score !== undefined
                ? `${marketPillar.score} / 100`
                : "Insufficient information"}
            </div>
            <div>{marketPillar?.explanation}</div>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader className="border-b border-[#EDF1F5] pb-3">
          <div className="flex items-center gap-2">
            <Globe2 className="h-4 w-4 text-[#0A66C2]" />
            <CardTitle>External Research &amp; Data Reliability Policy</CardTitle>
          </div>
          <CardDescription>
            VentureBoard never fabricates third-party TAM, CAGR, or competitor market share stats
          </CardDescription>
        </CardHeader>
        <CardContent className="pt-4 text-xs leading-relaxed text-[#666666] space-y-2">
          <p>
            Current demand elasticity (PED = {economics.summary.price_elasticity ?? "Insufficient data"})
            and Year-1 revenue run-rate (
            {formatCurrency(financials.summary.annual_revenue_inr, true, displayCurrency)}) are
            computed deterministically from your submitted price and volume assumptions.
          </p>
          <p>
            When external RAG sources are connected in the research pipeline phase, verified
            citations with publication dates will appear here alongside your user-supplied market
            estimates.
          </p>
        </CardContent>
      </Card>
    </div>
  );
}

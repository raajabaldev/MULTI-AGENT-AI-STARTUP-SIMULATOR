"use client";

import Link from "next/link";
import {
  AlertTriangle,
  ArrowRight,
  CheckCircle2,
  HelpCircle,
  ShieldAlert,
  TrendingUp,
} from "lucide-react";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { formatCurrency, type DisplayCurrency } from "@/lib/utils";
import type { EvaluationBundle, StartupListItem } from "@/types/ventureboard";

function BulletPanel({
  title,
  icon: Icon,
  iconColor,
  items,
  emptyText,
}: {
  title: string;
  icon: typeof TrendingUp;
  iconColor: string;
  items: string[];
  emptyText: string;
}) {
  return (
    <Card className="flex flex-col">
      <CardHeader className="border-b border-[#EDF1F5] pb-3">
        <div className="flex items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <Icon className="h-4 w-4 shrink-0" style={{ color: iconColor }} />
            <CardTitle>{title}</CardTitle>
          </div>
          <Badge variant="outline">{items.length}</Badge>
        </div>
      </CardHeader>
      <CardContent className="flex-1 pt-3">
        {items.length === 0 ? (
          <p className="text-xs text-[#666666]">{emptyText}</p>
        ) : (
          <ul className="space-y-2">
            {items.map((text, idx) => (
              <li
                key={`${idx}-${text.slice(0, 20)}`}
                className="flex items-start gap-2 border-b border-[#EDF1F5] pb-2 text-xs leading-relaxed text-[#191919] last:border-none last:pb-0"
              >
                <span
                  className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full"
                  style={{ backgroundColor: iconColor }}
                />
                <span>{text}</span>
              </li>
            ))}
          </ul>
        )}
      </CardContent>
    </Card>
  );
}

export function InsightsSection({
  evaluation,
  startups,
  searchQuery,
  displayCurrency,
  onSelectStartup,
}: {
  evaluation: EvaluationBundle;
  startups: StartupListItem[];
  searchQuery: string;
  displayCurrency: DisplayCurrency;
  onSelectStartup: (id: string) => void;
}) {
  const { feasibility } = evaluation;
  const query = searchQuery.trim().toLowerCase();
  const filteredStartups = query
    ? startups.filter(
        (s) =>
          s.startup_name.toLowerCase().includes(query) ||
          s.industry.toLowerCase().includes(query) ||
          s.business_model.toLowerCase().includes(query)
      )
    : startups;

  return (
    <section aria-label="Business insights and stored evaluations" className="space-y-4">
      <div>
        <h2 className="text-sm font-semibold text-[#191919]">
          Diagnostic Insights, Missing Data &amp; Recommendations
        </h2>
        <p className="text-xs text-[#666666]">
          Generated deterministically from stored startup answers and calculated financial indicators
        </p>
      </div>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-3">
        <BulletPanel
          title="Positive Factors"
          icon={TrendingUp}
          iconColor="#26865B"
          items={feasibility.positive_factors}
          emptyText="No positive criteria confirmed yet — complete more evaluation questions."
        />
        <BulletPanel
          title="Negative Factors & Risks"
          icon={ShieldAlert}
          iconColor="#C74747"
          items={feasibility.negative_factors}
          emptyText="No negative financial or structural indicators detected from current inputs."
        />
        <BulletPanel
          title="Financial Warnings"
          icon={AlertTriangle}
          iconColor="#D69E36"
          items={feasibility.warnings}
          emptyText="No active cash flow or capacity warnings."
        />
      </div>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <BulletPanel
          title="Missing Information & Unknowns"
          icon={HelpCircle}
          iconColor="#0A66C2"
          items={feasibility.missing_information}
          emptyText="All core inputs and readiness criteria are populated."
        />
        <BulletPanel
          title="Recommended Actions"
          icon={CheckCircle2}
          iconColor="#26865B"
          items={feasibility.recommended_actions}
          emptyText="Complete evaluation to surface prioritized actions."
        />
      </div>

      {/* Stored Evaluations Table */}
      <Card>
        <CardHeader className="flex flex-row flex-wrap items-center justify-between gap-2 border-b border-[#EDF1F5] pb-3.5">
          <div>
            <CardTitle>Stored Startup Evaluations ({startups.length})</CardTitle>
            <CardDescription className="mt-0.5">
              Click any saved startup to switch the active dashboard workspace
            </CardDescription>
          </div>
          <Link
            href="/startups"
            className="inline-flex items-center gap-1 text-xs font-medium text-[#0A66C2] hover:underline"
          >
            Manage all startups
            <ArrowRight className="h-3.5 w-3.5" />
          </Link>
        </CardHeader>

        <CardContent className="px-0 pb-0">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead className="pl-5">Startup</TableHead>
                <TableHead>Category / Model</TableHead>
                <TableHead>Feasibility</TableHead>
                <TableHead className="text-right">Annual Revenue</TableHead>
                <TableHead className="text-right">Capital Needed</TableHead>
                <TableHead>Evidence Quality</TableHead>
                <TableHead className="pr-5 text-right">Questionnaire</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {filteredStartups.length === 0 ? (
                <TableRow>
                  <TableCell colSpan={7} className="py-6 text-center text-xs text-[#666666]">
                    No stored startups match &ldquo;{searchQuery}&rdquo;.
                  </TableCell>
                </TableRow>
              ) : (
                filteredStartups.map((item) => {
                  const score = item.summary.overall_score;
                  const active = item.id === evaluation.startup.id;
                  return (
                    <TableRow
                      key={item.id}
                      onClick={() => onSelectStartup(item.id)}
                      className={`cursor-pointer ${active ? "bg-[#0A66C2]/5" : ""}`}
                    >
                      <TableCell className="pl-5">
                        <div className="flex items-center gap-1.5 font-semibold text-[#191919]">
                          <span>{item.startup_name}</span>
                          {item.is_demo && <Badge variant="warning">Demo</Badge>}
                          {active && <Badge variant="primary">Active</Badge>}
                        </div>
                        <div className="text-[11px] text-[#666666]">
                          {item.industry} · {item.target_city_market}
                        </div>
                      </TableCell>
                      <TableCell>
                        <div className="flex items-center gap-1.5">
                          <Badge variant="outline">{item.business_type}</Badge>
                          <span className="text-xs text-[#666666]">{item.business_model}</span>
                        </div>
                      </TableCell>
                      <TableCell>
                        {score !== null ? (
                          <span
                            className={`font-semibold tabular-nums ${
                              score >= 70
                                ? "text-[#26865B]"
                                : score >= 55
                                  ? "text-[#9A6E1B]"
                                  : "text-[#C74747]"
                            }`}
                          >
                            {score} / 100
                          </span>
                        ) : (
                          <span className="text-xs text-[#8C95A3]">Insufficient info</span>
                        )}
                      </TableCell>
                      <TableCell className="text-right font-medium tabular-nums">
                        {formatCurrency(item.summary.annual_revenue_inr, true, displayCurrency)}
                      </TableCell>
                      <TableCell className="text-right tabular-nums text-[#666666]">
                        {formatCurrency(item.summary.recommended_capital_inr, true, displayCurrency)}
                      </TableCell>
                      <TableCell>
                        <Badge
                          variant={
                            item.summary.confidence_level === "High"
                              ? "positive"
                              : item.summary.confidence_level === "Medium"
                                ? "warning"
                                : "outline"
                          }
                        >
                          {item.summary.confidence_level}
                        </Badge>
                      </TableCell>
                      <TableCell className="pr-5 text-right tabular-nums text-xs">
                        {item.summary.completion_pct}%
                      </TableCell>
                    </TableRow>
                  );
                })
              )}
            </TableBody>
          </Table>
        </CardContent>
      </Card>
    </section>
  );
}

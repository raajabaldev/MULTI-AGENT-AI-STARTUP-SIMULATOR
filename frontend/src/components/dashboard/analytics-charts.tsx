"use client";

import Link from "next/link";
import { useState } from "react";
import {
  Bar,
  CartesianGrid,
  Cell,
  ComposedChart,
  Line,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { ProvenanceBadge } from "@/components/shared/provenance-badge";
import { formatCurrency, type DisplayCurrency } from "@/lib/utils";
import type { EvaluationBundle } from "@/types/ventureboard";

export function AnalyticsCharts({
  evaluation,
  displayCurrency,
}: {
  evaluation: EvaluationBundle;
  displayCurrency: DisplayCurrency;
}) {
  const [showNetLine, setShowNetLine] = useState(true);
  const quarterly = evaluation.financials.quarterly_cash_flow;
  const costDistribution = evaluation.financials.cost_distribution;
  const totalMonthlyCost = costDistribution.reduce((sum, item) => sum + item.monthly_amount, 0);
  const provenance = evaluation.startup.is_demo ? "demo_data" : "calculated";

  return (
    <section
      aria-label="Primary financial analytics"
      className="grid grid-cols-1 gap-4 lg:grid-cols-12"
    >
      {/* A. Revenue vs Expenses */}
      <Card className="lg:col-span-7">
        <CardHeader className="flex flex-row flex-wrap items-start justify-between gap-2 border-b border-[#EDF1F5] pb-3.5">
          <div>
            <div className="flex items-center gap-2">
              <CardTitle>Revenue vs. Expenses</CardTitle>
              <ProvenanceBadge source={provenance} />
            </div>
            <CardDescription className="mt-0.5">
              Quarterly projected revenue, operating expenses, and net cash flow (24-month model)
            </CardDescription>
          </div>
          {quarterly.length > 0 && (
            <button
              type="button"
              onClick={() => setShowNetLine((prev) => !prev)}
              className={`rounded border px-2.5 py-1 text-[11px] font-medium transition-colors ${
                showNetLine
                  ? "border-[#26865B]/30 bg-[#26865B]/10 text-[#26865B]"
                  : "border-[#E2E8F0] bg-[#F8FAFC] text-[#666666]"
              }`}
            >
              {showNetLine ? "Net Cash Flow: On" : "Net Cash Flow: Off"}
            </button>
          )}
        </CardHeader>

        <CardContent className="pt-4">
          {quarterly.length === 0 ? (
            <div className="flex h-64 flex-col items-center justify-center rounded-md border border-dashed border-[#E2E8F0] bg-[#F8FAFC] p-6 text-center">
              <p className="text-xs font-medium text-[#191919]">
                Insufficient financial inputs to project quarterly revenue vs. expenses.
              </p>
              <p className="mt-1 text-[11.5px] text-[#666666]">
                Enter selling price, expected volume, and operating costs in the questionnaire.
              </p>
              <Link
                href={`/evaluations/${evaluation.startup.id}`}
                className="mt-3 text-xs font-semibold text-[#0A66C2] hover:underline"
              >
                Update questionnaire answers →
              </Link>
            </div>
          ) : (
            <>
              <div className="mb-3 flex flex-wrap items-center gap-4 text-[11.5px] text-[#666666]">
                <span className="inline-flex items-center gap-1.5">
                  <span className="h-2.5 w-2.5 rounded-xs bg-[#0A66C2]" />
                  Projected Revenue
                </span>
                <span className="inline-flex items-center gap-1.5">
                  <span className="h-2.5 w-2.5 rounded-xs bg-[#172B4D]" />
                  Operating Expenses
                </span>
                {showNetLine && (
                  <span className="inline-flex items-center gap-1.5">
                    <span className="h-0.5 w-3.5 bg-[#26865B]" />
                    Net Cash Flow
                  </span>
                )}
              </div>

              <div className="h-72 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <ComposedChart
                    data={quarterly}
                    margin={{ top: 8, right: 12, left: 4, bottom: 0 }}
                  >
                    <CartesianGrid strokeDasharray="3 3" stroke="#EDF1F5" vertical={false} />
                    <XAxis
                      dataKey="period"
                      tick={{ fill: "#666666", fontSize: 11 }}
                      axisLine={{ stroke: "#E2E8F0" }}
                      tickLine={false}
                    />
                    <YAxis
                      tickFormatter={(v) => formatCurrency(Number(v), true, displayCurrency)}
                      tick={{ fill: "#666666", fontSize: 11 }}
                      axisLine={false}
                      tickLine={false}
                      width={72}
                    />
                    <Tooltip
                      cursor={{ fill: "#F8FAFC" }}
                      contentStyle={{
                        backgroundColor: "#FFFFFF",
                        borderColor: "#E2E8F0",
                        borderRadius: "6px",
                        fontSize: "12px",
                        boxShadow: "0 4px 12px rgba(16,24,40,0.08)",
                      }}
                      formatter={(value, name) => {
                        const labels: Record<string, string> = {
                          revenue: "Revenue",
                          expenses: "Expenses",
                          net_cash_flow: "Net Cash Flow",
                        };
                        return [
                          formatCurrency(Number(value ?? 0), false, displayCurrency),
                          labels[String(name)] ?? String(name),
                        ];
                      }}
                    />
                    <Bar dataKey="revenue" fill="#0A66C2" radius={[3, 3, 0, 0]} maxBarSize={24} />
                    <Bar dataKey="expenses" fill="#172B4D" radius={[3, 3, 0, 0]} maxBarSize={24} />
                    {showNetLine && (
                      <Line
                        type="monotone"
                        dataKey="net_cash_flow"
                        stroke="#26865B"
                        strokeWidth={2}
                        dot={{ r: 3, fill: "#26865B" }}
                        activeDot={{ r: 5 }}
                      />
                    )}
                  </ComposedChart>
                </ResponsiveContainer>
              </div>
            </>
          )}
        </CardContent>
      </Card>

      {/* B. Cost Distribution */}
      <Card className="lg:col-span-5">
        <CardHeader className="border-b border-[#EDF1F5] pb-3.5">
          <div className="flex items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <CardTitle>Monthly Cost Distribution</CardTitle>
              <ProvenanceBadge source={provenance} />
            </div>
            <span className="text-xs font-semibold text-[#172B4D] tabular-nums">
              {totalMonthlyCost > 0
                ? `${formatCurrency(totalMonthlyCost, true, displayCurrency)}/mo`
                : "No cost data"}
            </span>
          </div>
          <CardDescription>
            Expense allocation derived from your submitted operating cost items
          </CardDescription>
        </CardHeader>

        <CardContent className="pt-4">
          {costDistribution.length === 0 ? (
            <div className="flex h-64 flex-col items-center justify-center rounded-md border border-dashed border-[#E2E8F0] bg-[#F8FAFC] p-6 text-center">
              <p className="text-xs font-medium text-[#191919]">No monthly expense inputs entered.</p>
              <p className="mt-1 text-[11.5px] text-[#666666]">
                Complete cost questions to visualize expense proportions.
              </p>
            </div>
          ) : (
            <div className="grid grid-cols-1 items-center gap-4 sm:grid-cols-12">
              <div className="h-56 sm:col-span-5">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={costDistribution}
                      dataKey="monthly_amount"
                      nameKey="category"
                      cx="50%"
                      cy="50%"
                      innerRadius={52}
                      outerRadius={80}
                      paddingAngle={2}
                      stroke="#FFFFFF"
                      strokeWidth={2}
                    >
                      {costDistribution.map((entry) => (
                        <Cell key={entry.category} fill={entry.color} />
                      ))}
                    </Pie>
                    <Tooltip
                      contentStyle={{
                        backgroundColor: "#FFFFFF",
                        borderColor: "#E2E8F0",
                        borderRadius: "6px",
                        fontSize: "12px",
                      }}
                      formatter={(value) =>
                        formatCurrency(Number(value ?? 0), false, displayCurrency)
                      }
                    />
                  </PieChart>
                </ResponsiveContainer>
              </div>

              <div className="space-y-2.5 sm:col-span-7">
                {costDistribution.map((item) => (
                  <div
                    key={item.category}
                    className="flex items-center justify-between gap-2 border-b border-[#EDF1F5] pb-1.5 last:border-none last:pb-0"
                  >
                    <div className="flex min-w-0 items-center gap-2">
                      <span
                        className="h-2.5 w-2.5 shrink-0 rounded-xs"
                        style={{ backgroundColor: item.color }}
                      />
                      <span className="truncate text-xs text-[#191919]">{item.category}</span>
                    </div>
                    <div className="flex shrink-0 items-center gap-2.5 tabular-nums text-xs">
                      <span className="font-medium text-[#191919]">
                        {formatCurrency(item.monthly_amount, true, displayCurrency)}
                      </span>
                      <span className="w-11 text-right text-[#666666]">{item.percentage}%</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </CardContent>
      </Card>
    </section>
  );
}

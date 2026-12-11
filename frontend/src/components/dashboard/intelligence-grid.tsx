"use client";

import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ReferenceLine,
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
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import { ProvenanceBadge } from "@/components/shared/provenance-badge";
import { formatCurrency, type DisplayCurrency } from "@/lib/utils";
import type { EvaluationBundle } from "@/types/ventureboard";

export function IntelligenceGrid({
  evaluation,
  displayCurrency,
}: {
  evaluation: EvaluationBundle;
  displayCurrency: DisplayCurrency;
}) {
  const { feasibility, economics, financials, startup } = evaluation;
  const provenance = startup.is_demo ? "demo_data" : "calculated";

  return (
    <section aria-label="Business intelligence analytics" className="space-y-4">
      <div>
        <h2 className="text-sm font-semibold text-[#191919]">
          Feasibility &amp; Deterministic Engine Analytics
        </h2>
        <p className="text-xs text-[#666666]">
          Transparent scoring pillars, 24-month cash flow, cost curves, and unit break-even
        </p>
      </div>

      <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-3">
        {/* 1. 6-Pillar Feasibility Breakdown */}
        <Card>
          <CardHeader className="border-b border-[#EDF1F5] pb-3">
            <div className="flex items-center justify-between">
              <CardTitle>Feasibility Breakdown</CardTitle>
              <ProvenanceBadge source={provenance} />
            </div>
            <CardDescription>Configurable weighted evaluation across 6 criteria</CardDescription>
          </CardHeader>
          <CardContent className="pt-4 space-y-3">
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
                <div key={pillar.key} className="space-y-1">
                  <div className="flex items-center justify-between text-xs">
                    <span className="font-medium text-[#191919]">{pillar.name}</span>
                    <span className="tabular-nums text-[#666666]">
                      {pillar.score !== null ? (
                        <>
                          <strong className="text-[#191919]">{pillar.score}</strong>/100 ({pillar.weight_pct}%)
                        </>
                      ) : (
                        <Badge variant="outline">Insufficient info</Badge>
                      )}
                    </span>
                  </div>
                  <Progress value={pillar.score ?? 0} indicatorColor={barColor} />
                </div>
              );
            })}
          </CardContent>
        </Card>

        {/* 2. Cash Flow Projections */}
        <Card>
          <CardHeader className="border-b border-[#EDF1F5] pb-3">
            <div className="flex items-center justify-between">
              <CardTitle>Quarterly Cash Flow</CardTitle>
              <ProvenanceBadge source={provenance} />
            </div>
            <CardDescription>Projected net cash flow across 8 quarters</CardDescription>
          </CardHeader>
          <CardContent className="pt-4">
            {financials.quarterly_cash_flow.length === 0 ? (
              <div className="flex h-52 items-center justify-center rounded-md border border-dashed border-[#E2E8F0] bg-[#F8FAFC] p-4 text-center text-xs text-[#666666]">
                Insufficient revenue/expense data for cash flow curve.
              </div>
            ) : (
              <div className="h-52 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart
                    data={financials.quarterly_cash_flow}
                    margin={{ top: 6, right: 8, left: 4, bottom: 0 }}
                  >
                    <CartesianGrid strokeDasharray="3 3" stroke="#EDF1F5" vertical={false} />
                    <XAxis
                      dataKey="period"
                      tick={{ fill: "#666666", fontSize: 11 }}
                      tickLine={false}
                    />
                    <YAxis
                      tickFormatter={(v) => formatCurrency(Number(v), true, displayCurrency)}
                      tick={{ fill: "#666666", fontSize: 11 }}
                      axisLine={false}
                      tickLine={false}
                      width={64}
                    />
                    <ReferenceLine y={0} stroke="#94A3B8" strokeDasharray="3 3" />
                    <Tooltip
                      contentStyle={{
                        backgroundColor: "#FFFFFF",
                        borderColor: "#E2E8F0",
                        borderRadius: "6px",
                        fontSize: "12px",
                      }}
                      formatter={(v) => [
                        formatCurrency(Number(v ?? 0), false, displayCurrency),
                        "Net Cash Flow",
                      ]}
                    />
                    <Bar
                      dataKey="net_cash_flow"
                      fill="#0A66C2"
                      radius={[3, 3, 0, 0]}
                      maxBarSize={22}
                    />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            )}
          </CardContent>
        </Card>

        {/* 3. Break-Even Analysis */}
        <Card>
          <CardHeader className="border-b border-[#EDF1F5] pb-3">
            <div className="flex items-center justify-between">
              <CardTitle>Break-Even Analysis</CardTitle>
              <ProvenanceBadge source={provenance} />
            </div>
            <CardDescription>
              {economics.summary.break_even_quantity !== null
                ? `Monthly BEP = ${economics.summary.break_even_quantity} ${economics.unit_label}s`
                : "Revenue vs. Total Cost curve"}
            </CardDescription>
          </CardHeader>
          <CardContent className="pt-4">
            {economics.charts.break_even_curve.length === 0 ? (
              <div className="flex h-52 items-center justify-center rounded-md border border-dashed border-[#E2E8F0] bg-[#F8FAFC] p-4 text-center text-xs text-[#666666]">
                Requires selling price, variable cost, and fixed cost.
              </div>
            ) : (
              <div className="h-52 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart
                    data={economics.charts.break_even_curve}
                    margin={{ top: 6, right: 8, left: 4, bottom: 0 }}
                  >
                    <CartesianGrid strokeDasharray="3 3" stroke="#EDF1F5" vertical={false} />
                    <XAxis
                      dataKey="units"
                      tick={{ fill: "#666666", fontSize: 11 }}
                      tickLine={false}
                    />
                    <YAxis
                      tickFormatter={(v) => formatCurrency(Number(v), true, displayCurrency)}
                      tick={{ fill: "#666666", fontSize: 11 }}
                      axisLine={false}
                      tickLine={false}
                      width={64}
                    />
                    <Tooltip
                      contentStyle={{
                        backgroundColor: "#FFFFFF",
                        borderColor: "#E2E8F0",
                        borderRadius: "6px",
                        fontSize: "12px",
                      }}
                      formatter={(v) => formatCurrency(Number(v ?? 0), false, displayCurrency)}
                      labelFormatter={(label) => `${label} ${economics.unit_label}s/mo`}
                    />
                    <Legend wrapperStyle={{ fontSize: "11px" }} />
                    <Line
                      type="monotone"
                      dataKey="revenue"
                      name="Revenue"
                      stroke="#26865B"
                      strokeWidth={2}
                      dot={false}
                    />
                    <Line
                      type="monotone"
                      dataKey="total_cost"
                      name="Total Cost"
                      stroke="#C74747"
                      strokeWidth={2}
                      dot={false}
                    />
                    <Line
                      type="monotone"
                      dataKey="fixed_cost"
                      name="Fixed Cost"
                      stroke="#8C95A3"
                      strokeWidth={1.5}
                      strokeDasharray="4 4"
                      dot={false}
                    />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </section>
  );
}

"use client";

import Link from "next/link";
import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { ClipboardEdit } from "lucide-react";
import { useWorkspace } from "@/components/layout/app-shell";
import { EmptyStartupState } from "@/components/shared/empty-startup-state";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { formatCurrency, formatNumber } from "@/lib/utils";

export default function EconomicsPage() {
  const { activeEvaluation, displayCurrency } = useWorkspace();

  if (!activeEvaluation) {
    return (
      <EmptyStartupState
        title="Economics Engine"
        message="Submit a startup idea and complete its questionnaire to compute microeconomic cost curves, contribution margin, break-even, and elasticity."
      />
    );
  }

  const { startup, economics } = activeEvaluation;
  const s = economics.summary;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-xl font-semibold tracking-tight text-[#191919]">
              Economics Engine — {startup.startup_name}
            </h1>
            <Badge variant="primary">Deterministic Python Math</Badge>
          </div>
          <p className="mt-1 text-xs text-[#666666]">
            Microeconomic cost structures, unit contribution, break-even analysis, and demand
            elasticity per <strong>{economics.unit_label}</strong>.
          </p>
        </div>

        <Link href={`/evaluations/${startup.id}`}>
          <Button variant="secondary" size="sm">
            <ClipboardEdit className="h-3.5 w-3.5" />
            Revise Inputs
          </Button>
        </Link>
      </div>

      {/* Top Economics Summary */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {[
          {
            label: "Contribution Margin / Unit",
            val: formatCurrency(s.contribution_margin_inr, false, displayCurrency),
            sub:
              s.contribution_margin_ratio_pct !== null
                ? `${s.contribution_margin_ratio_pct}% margin ratio`
                : "Price - Variable Cost",
          },
          {
            label: "Break-Even Quantity",
            val:
              s.break_even_quantity !== null
                ? `${formatNumber(s.break_even_quantity)} ${economics.unit_label}s/mo`
                : "Insufficient data",
            sub:
              s.break_even_revenue_inr !== null
                ? `Break-even revenue: ${formatCurrency(s.break_even_revenue_inr, true, displayCurrency)}/mo`
                : "Requires positive contribution margin",
          },
          {
            label: "Average Cost (AC / SAC)",
            val: formatCurrency(s.average_cost_per_unit_inr, false, displayCurrency),
            sub: `MC: ${formatCurrency(s.marginal_cost_per_unit_inr, false, displayCurrency)}`,
          },
          {
            label: "Price Elasticity (PED)",
            val: s.price_elasticity !== null ? String(s.price_elasticity) : "Insufficient data",
            sub:
              s.equilibrium_price_inr !== null
                ? `Modelled Eq. Price: ${formatCurrency(s.equilibrium_price_inr, false, displayCurrency)}`
                : "Requires price & volume",
          },
        ].map((item) => (
          <Card key={item.label}>
            <CardContent className="p-4">
              <div className="text-xs font-medium text-[#666666]">{item.label}</div>
              <div className="mt-1.5 text-lg font-semibold text-[#191919] tabular-nums">
                {item.val}
              </div>
              <div className="mt-1 text-[11px] text-[#666666]">{item.sub}</div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Charts: SAC/LAC/MC Cost Curves & Demand-Supply */}
      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <Card>
          <CardHeader className="border-b border-[#EDF1F5] pb-3">
            <CardTitle>Short-Run (SAC) &amp; Long-Run (LAC) Cost Curves</CardTitle>
            <CardDescription>
              Average cost behaviour across volume multipliers (0.25× to 1.8× baseline)
            </CardDescription>
          </CardHeader>
          <CardContent className="pt-4">
            {economics.charts.cost_curve.length === 0 ? (
              <div className="flex h-60 items-center justify-center rounded border border-dashed border-[#E2E8F0] bg-[#F8FAFC] text-xs text-[#666666]">
                Enter fixed cost, variable cost, and expected volume to plot SAC/LAC/MC curves.
              </div>
            ) : (
              <div className="h-64 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart
                    data={economics.charts.cost_curve}
                    margin={{ top: 8, right: 12, left: 4, bottom: 0 }}
                  >
                    <CartesianGrid strokeDasharray="3 3" stroke="#EDF1F5" vertical={false} />
                    <XAxis dataKey="quantity" tick={{ fill: "#666666", fontSize: 11 }} />
                    <YAxis
                      tickFormatter={(v) => formatCurrency(Number(v), true, displayCurrency)}
                      tick={{ fill: "#666666", fontSize: 11 }}
                      width={66}
                    />
                    <Tooltip
                      formatter={(v) => formatCurrency(Number(v ?? 0), false, displayCurrency)}
                      labelFormatter={(q) => `Output: ${q} ${economics.unit_label}s/mo`}
                    />
                    <Legend wrapperStyle={{ fontSize: "11px" }} />
                    <Line type="monotone" dataKey="sac" name="SAC (Short-Run AC)" stroke="#0A66C2" strokeWidth={2} />
                    <Line type="monotone" dataKey="lac" name="LAC (Long-Run AC)" stroke="#26865B" strokeWidth={2} />
                    <Line type="monotone" dataKey="mc" name="Marginal Cost (MC)" stroke="#D69E36" strokeWidth={2} />
                    <Line type="monotone" dataKey="avc" name="AVC" stroke="#172B4D" strokeDasharray="4 4" strokeWidth={1.5} />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="border-b border-[#EDF1F5] pb-3">
            <CardTitle>Demand &amp; Supply Equilibrium Sensitivity</CardTitle>
            <CardDescription>
              Modelled quantity demanded vs. supplied across +/-30% price variations
            </CardDescription>
          </CardHeader>
          <CardContent className="pt-4">
            {economics.charts.demand_supply_curve.length === 0 ? (
              <div className="flex h-60 items-center justify-center rounded border border-dashed border-[#E2E8F0] bg-[#F8FAFC] text-xs text-[#666666]">
                Requires selling price and monthly volume inputs.
              </div>
            ) : (
              <div className="h-64 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart
                    data={economics.charts.demand_supply_curve}
                    margin={{ top: 8, right: 12, left: 0, bottom: 0 }}
                  >
                    <CartesianGrid strokeDasharray="3 3" stroke="#EDF1F5" vertical={false} />
                    <XAxis
                      dataKey="price"
                      tickFormatter={(v) => formatCurrency(Number(v), true, displayCurrency)}
                      tick={{ fill: "#666666", fontSize: 11 }}
                    />
                    <YAxis tick={{ fill: "#666666", fontSize: 11 }} width={52} />
                    <Tooltip
                      labelFormatter={(p) =>
                        `Price: ${formatCurrency(Number(p), false, displayCurrency)}`
                      }
                    />
                    <Legend wrapperStyle={{ fontSize: "11px" }} />
                    <Line
                      type="monotone"
                      dataKey="quantity_demanded"
                      name="Quantity Demanded (Qd)"
                      stroke="#0A66C2"
                      strokeWidth={2}
                    />
                    <Line
                      type="monotone"
                      dataKey="quantity_supplied"
                      name="Quantity Supplied (Qs)"
                      stroke="#26865B"
                      strokeWidth={2}
                    />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Conditional Production Section (ONLY when relevant) */}
      {economics.production_relevant && economics.charts.production_schedule.length > 0 && (
        <Card>
          <CardHeader className="border-b border-[#EDF1F5] pb-3">
            <CardTitle>Production Function Schedule (TP, AP, MP)</CardTitle>
            <CardDescription>
              Applied selectively because {startup.startup_name} involves physical production
            </CardDescription>
          </CardHeader>
          <CardContent className="px-0 pb-0">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead className="pl-5">Workers (L)</TableHead>
                  <TableHead className="text-right">Total Product (TP)</TableHead>
                  <TableHead className="text-right">Average Product (AP)</TableHead>
                  <TableHead className="pr-5 text-right">Marginal Product (MP)</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {economics.charts.production_schedule.map((row) => (
                  <TableRow key={row.labour_units}>
                    <TableCell className="pl-5 font-medium tabular-nums">
                      {row.labour_units} workers
                    </TableCell>
                    <TableCell className="text-right tabular-nums">{row.tp}</TableCell>
                    <TableCell className="text-right tabular-nums">{row.ap}</TableCell>
                    <TableCell className="pr-5 text-right tabular-nums">{row.mp}</TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </CardContent>
        </Card>
      )}

      {/* Full Formula & Assumptions Ledger */}
      <Card>
        <CardHeader className="border-b border-[#EDF1F5] pb-3">
          <CardTitle>Economic Formulas, Inputs &amp; Explanations</CardTitle>
          <CardDescription>
            Every calculation discloses its exact inputs, formula, units, and assumptions
          </CardDescription>
        </CardHeader>
        <CardContent className="px-0 pb-0">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead className="pl-5">Concept</TableHead>
                <TableHead>Formula</TableHead>
                <TableHead className="text-right">Result</TableHead>
                <TableHead>Explanation &amp; Assumptions</TableHead>
                <TableHead className="pr-5 text-right">Status</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {economics.metrics.map((m) => (
                <TableRow key={m.key}>
                  <TableCell className="pl-5 font-semibold text-[#191919]">{m.name}</TableCell>
                  <TableCell className="font-mono text-[11px] text-[#666666]">{m.formula}</TableCell>
                  <TableCell className="text-right font-semibold tabular-nums">
                    {typeof m.result === "number"
                      ? m.unit.includes("₹")
                        ? formatCurrency(m.result, false, displayCurrency)
                        : `${formatNumber(m.result)} ${m.unit}`
                      : m.result ?? "Insufficient data"}
                  </TableCell>
                  <TableCell className="max-w-md text-[11.5px] text-[#666666]">
                    <div>{m.explanation}</div>
                    {m.assumptions.length > 0 && (
                      <div className="mt-0.5 text-[11px] text-[#9A6E1B]">
                        Assumption: {m.assumptions.join(" ")}
                      </div>
                    )}
                    {m.missing_inputs.length > 0 && (
                      <div className="mt-0.5 text-[11px] text-[#C74747]">
                        Missing: {m.missing_inputs.join(", ")}
                      </div>
                    )}
                  </TableCell>
                  <TableCell className="pr-5 text-right">
                    <Badge
                      variant={
                        m.status === "calculated"
                          ? "positive"
                          : m.status === "not_applicable"
                            ? "outline"
                            : "warning"
                      }
                    >
                      {m.status === "calculated"
                        ? "Calculated"
                        : m.status === "not_applicable"
                          ? "N/A"
                          : "Missing Data"}
                    </Badge>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>
    </div>
  );
}

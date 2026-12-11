"use client";

import { useEffect, useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { useWorkspace } from "@/components/layout/app-shell";
import { EmptyStartupState } from "@/components/shared/empty-startup-state";
import { ventureApi } from "@/lib/api";
import { formatCurrency, formatNumber } from "@/lib/utils";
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
import type { FinancialSummary } from "@/types/ventureboard";

export default function ScenarioSimulatorPage() {
  const { activeEvaluation, displayCurrency } = useWorkspace();

  const [priceMult, setPriceMult] = useState(1.0);
  const [volMult, setVolMult] = useState(1.0);
  const [mktMult, setMktMult] = useState(1.0);
  const [fcMult, setFcMult] = useState(1.0);
  const [vcMult, setVcMult] = useState(1.0);
  const [growthRate, setGrowthRate] = useState(4.0);
  const [churnDelta, setChurnDelta] = useState(0.0);

  const [simResult, setSimResult] = useState<Record<
    "base" | "optimistic" | "pessimistic" | "custom",
    {
      summary: FinancialSummary;
      quarterly_cash_flow: { period: string; revenue: number; expenses: number; net_cash_flow: number }[];
    }
  > | null>(null);
  const [loading, setLoading] = useState(false);

  const startupId = activeEvaluation?.startup.id;

  useEffect(() => {
    if (!startupId) return;
    let active = true;
    ventureApi
      .simulateScenarios(startupId, {
        selling_price_multiplier: priceMult,
        volume_multiplier: volMult,
        marketing_budget_multiplier: mktMult,
        fixed_cost_multiplier: fcMult,
        variable_cost_multiplier: vcMult,
        churn_delta_pct: churnDelta,
        growth_rate_monthly_pct: growthRate,
      })
      .then((res) => {
        if (active) setSimResult(res.scenarios);
      })
      .catch(() => {})
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [startupId, priceMult, volMult, mktMult, fcMult, vcMult, growthRate, churnDelta]);

  if (!activeEvaluation) {
    return (
      <EmptyStartupState
        title="Scenario Simulator"
        message="Submit a startup idea and complete its financial inputs to simulate Base, Optimistic, Pessimistic, and Custom what-if scenarios."
      />
    );
  }

  const resetAll = () => {
    setPriceMult(1.0);
    setVolMult(1.0);
    setMktMult(1.0);
    setFcMult(1.0);
    setVcMult(1.0);
    setGrowthRate(4.0);
    setChurnDelta(0.0);
  };

  const chartData = simResult
    ? [
        {
          scenario: "Pessimistic",
          annual_revenue: simResult.pessimistic.summary.annual_revenue_inr ?? 0,
          annual_net_profit: simResult.pessimistic.summary.net_profit_annual_inr ?? 0,
        },
        {
          scenario: "Base Case",
          annual_revenue: simResult.base.summary.annual_revenue_inr ?? 0,
          annual_net_profit: simResult.base.summary.net_profit_annual_inr ?? 0,
        },
        {
          scenario: "Optimistic",
          annual_revenue: simResult.optimistic.summary.annual_revenue_inr ?? 0,
          annual_net_profit: simResult.optimistic.summary.net_profit_annual_inr ?? 0,
        },
        {
          scenario: "Custom What-If",
          annual_revenue: simResult.custom.summary.annual_revenue_inr ?? 0,
          annual_net_profit: simResult.custom.summary.net_profit_annual_inr ?? 0,
        },
      ]
    : [];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-xl font-semibold tracking-tight text-[#191919]">
              Scenario Simulator — {activeEvaluation.startup.startup_name}
            </h1>
            <Badge variant="primary">{loading ? "Simulating..." : "Python Engine Live"}</Badge>
          </div>
          <p className="mt-1 text-xs text-[#666666]">
            Stress-test pricing, volume, costs, growth, and churn across Pessimistic, Base,
            Optimistic, and Custom models.
          </p>
        </div>

        <Button type="button" variant="secondary" size="sm" onClick={resetAll}>
          Reset Custom Sliders
        </Button>
      </div>

      {/* Sliders */}
      <Card>
        <CardHeader className="border-b border-[#EDF1F5] pb-3">
          <CardTitle>Custom What-If Controls</CardTitle>
          <CardDescription>Adjust multipliers relative to your submitted baseline</CardDescription>
        </CardHeader>
        <CardContent className="grid grid-cols-1 gap-4 pt-4 sm:grid-cols-2 lg:grid-cols-4">
          {[
            {
              label: `Selling Price (${Math.round(priceMult * 100)}%)`,
              val: priceMult,
              min: 0.6,
              max: 1.5,
              step: 0.05,
              set: setPriceMult,
            },
            {
              label: `Customer / Unit Volume (${Math.round(volMult * 100)}%)`,
              val: volMult,
              min: 0.5,
              max: 2.0,
              step: 0.05,
              set: setVolMult,
            },
            {
              label: `Marketing Budget (${Math.round(mktMult * 100)}%)`,
              val: mktMult,
              min: 0.5,
              max: 2.0,
              step: 0.05,
              set: setMktMult,
            },
            {
              label: `Fixed OpEx (${Math.round(fcMult * 100)}%)`,
              val: fcMult,
              min: 0.7,
              max: 1.5,
              step: 0.05,
              set: setFcMult,
            },
            {
              label: `Variable Unit Cost (${Math.round(vcMult * 100)}%)`,
              val: vcMult,
              min: 0.7,
              max: 1.5,
              step: 0.05,
              set: setVcMult,
            },
            {
              label: `Monthly Growth Rate (${growthRate}%/mo)`,
              val: growthRate,
              min: 0,
              max: 15,
              step: 0.5,
              set: setGrowthRate,
            },
            {
              label: `Monthly Churn Delta (${churnDelta >= 0 ? "+" : ""}${churnDelta}%)`,
              val: churnDelta,
              min: -3,
              max: 5,
              step: 0.5,
              set: setChurnDelta,
            },
          ].map((ctl) => (
            <div key={ctl.label} className="space-y-1.5">
              <div className="text-xs font-medium text-[#191919] tabular-nums">{ctl.label}</div>
              <input
                type="range"
                min={ctl.min}
                max={ctl.max}
                step={ctl.step}
                value={ctl.val}
                onChange={(e) => ctl.set(Number(e.target.value))}
                className="w-full accent-[#0A66C2]"
              />
            </div>
          ))}
        </CardContent>
      </Card>

      {/* Scenario Comparison Chart & Table */}
      <Card>
        <CardHeader className="border-b border-[#EDF1F5] pb-3">
          <CardTitle>Annualized Revenue vs. Net Profit Across Scenarios</CardTitle>
        </CardHeader>
        <CardContent className="pt-4">
          {chartData.length === 0 ? (
            <div className="h-56 flex items-center justify-center text-xs text-[#666666]">
              Complete core revenue &amp; cost inputs in the questionnaire to run simulations.
            </div>
          ) : (
            <div className="h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={chartData} margin={{ top: 8, right: 12, left: 6, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#EDF1F5" vertical={false} />
                  <XAxis dataKey="scenario" tick={{ fill: "#666666", fontSize: 11 }} />
                  <YAxis
                    tickFormatter={(v) => formatCurrency(Number(v), true, displayCurrency)}
                    tick={{ fill: "#666666", fontSize: 11 }}
                    width={72}
                  />
                  <Tooltip
                    formatter={(v) => formatCurrency(Number(v ?? 0), false, displayCurrency)}
                  />
                  <Legend wrapperStyle={{ fontSize: "11px" }} />
                  <Bar dataKey="annual_revenue" name="Annual Revenue" fill="#0A66C2" radius={[3, 3, 0, 0]} />
                  <Bar dataKey="annual_net_profit" name="Annual Net Profit" fill="#26865B" radius={[3, 3, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}
        </CardContent>
      </Card>

      {simResult && (
        <Card>
          <CardHeader className="border-b border-[#EDF1F5] pb-3">
            <CardTitle>Scenario Sensitivity Matrix</CardTitle>
          </CardHeader>
          <CardContent className="px-0 pb-0">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead className="pl-5">Metric</TableHead>
                  <TableHead className="text-right">Pessimistic</TableHead>
                  <TableHead className="text-right">Base Case</TableHead>
                  <TableHead className="text-right">Optimistic</TableHead>
                  <TableHead className="pr-5 text-right">Custom What-If</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {[
                  {
                    label: "Annualized Revenue",
                    fmt: (s: FinancialSummary) =>
                      formatCurrency(s.annual_revenue_inr, true, displayCurrency),
                  },
                  {
                    label: "Annualized Net Profit",
                    fmt: (s: FinancialSummary) =>
                      formatCurrency(s.net_profit_annual_inr, true, displayCurrency),
                  },
                  {
                    label: "Monthly Break-Even Units",
                    fmt: (s: FinancialSummary) =>
                      s.break_even_units_monthly !== null
                        ? `${formatNumber(s.break_even_units_monthly, 1)}`
                        : "Insufficient data",
                  },
                  {
                    label: "Cash Runway",
                    fmt: (s: FinancialSummary) =>
                      typeof s.cash_runway_months === "number"
                        ? `${s.cash_runway_months} mo`
                        : String(s.cash_runway_months ?? "Insufficient data"),
                  },
                  {
                    label: "CAC",
                    fmt: (s: FinancialSummary) => formatCurrency(s.cac_inr, false, displayCurrency),
                  },
                  {
                    label: "LTV",
                    fmt: (s: FinancialSummary) => formatCurrency(s.ltv_inr, false, displayCurrency),
                  },
                  {
                    label: "24-Month NPV",
                    fmt: (s: FinancialSummary) => formatCurrency(s.npv_inr, true, displayCurrency),
                  },
                ].map((row) => (
                  <TableRow key={row.label}>
                    <TableCell className="pl-5 font-semibold">{row.label}</TableCell>
                    <TableCell className="text-right tabular-nums">
                      {row.fmt(simResult.pessimistic.summary)}
                    </TableCell>
                    <TableCell className="text-right tabular-nums">
                      {row.fmt(simResult.base.summary)}
                    </TableCell>
                    <TableCell className="text-right tabular-nums text-[#26865B]">
                      {row.fmt(simResult.optimistic.summary)}
                    </TableCell>
                    <TableCell className="pr-5 text-right tabular-nums font-semibold text-[#0A66C2]">
                      {row.fmt(simResult.custom.summary)}
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </CardContent>
        </Card>
      )}
    </div>
  );
}

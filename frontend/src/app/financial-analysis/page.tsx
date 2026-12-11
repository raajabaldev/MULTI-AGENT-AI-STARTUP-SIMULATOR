"use client";

import { useState } from "react";
import {
  Area,
  AreaChart,
  CartesianGrid,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { RefreshCw } from "lucide-react";
import { useWorkspace } from "@/components/layout/app-shell";
import { EmptyStartupState } from "@/components/shared/empty-startup-state";
import { ProvenanceBadge } from "@/components/shared/provenance-badge";
import { ventureApi } from "@/lib/api";
import { formatCurrency, formatNumber } from "@/lib/utils";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";

export default function FinancialAnalysisPage() {
  const { activeEvaluation, displayCurrency, setActiveEvaluationDirect } = useWorkspace();

  const [priceOverride, setPriceOverride] = useState("");
  const [volumeOverride, setVolumeOverride] = useState("");
  const [fixedCostOverride, setFixedCostOverride] = useState("");
  const [varCostOverride, setVarCostOverride] = useState("");
  const [growthRate, setGrowthRate] = useState("4");
  const [recalculating, setRecalculating] = useState(false);
  const [error, setError] = useState<string | null>(null);

  if (!activeEvaluation) {
    return (
      <EmptyStartupState
        title="Financial Analysis Engine"
        message="Submit a startup idea and complete the questionnaire to calculate NPV, IRR, ROI, CAC, LTV, burn rate, runway, and 24-month cash flows in INR."
      />
    );
  }

  const { startup, financials } = activeEvaluation;

  const handleRecalculate = async (reset = false) => {
    setRecalculating(true);
    setError(null);
    try {
      const overrides: Record<string, number | null> = reset
        ? {}
        : {
            ...(priceOverride !== "" ? { selling_price_per_unit_inr: Number(priceOverride) } : {}),
            ...(volumeOverride !== "" ? { monthly_volume_units: Number(volumeOverride) } : {}),
            ...(fixedCostOverride !== "" ? { monthly_fixed_cost_inr: Number(fixedCostOverride) } : {}),
            ...(varCostOverride !== "" ? { variable_cost_per_unit_inr: Number(varCostOverride) } : {}),
          };
      if (reset) {
        setPriceOverride("");
        setVolumeOverride("");
        setFixedCostOverride("");
        setVarCostOverride("");
        setGrowthRate("4");
      }
      const updated = await ventureApi.recalculateFinancials(
        startup.id,
        overrides,
        reset ? 4.0 : Number(growthRate || 4)
      );
      setActiveEvaluationDirect(updated);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to recalculate financials.");
    } finally {
      setRecalculating(false);
    }
  };

  const formatMetricValue = (value: number | string | null, unit: string) => {
    if (value === null || value === undefined) return "Insufficient data";
    if (typeof value === "string") return value;
    if (unit.startsWith("₹")) return formatCurrency(value, false, displayCurrency);
    if (unit === "%" || unit === "×") return `${formatNumber(value, 2)}${unit}`;
    return `${formatNumber(value, 1)} ${unit}`.trim();
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-xl font-semibold tracking-tight text-[#191919]">
              Financial Analysis — {startup.startup_name}
            </h1>
            <Badge variant="primary">INR / en-IN</Badge>
          </div>
          <p className="mt-1 text-xs text-[#666666]">
            Deterministic calculations for profitability, capital requirements, unit ratios, NPV,
            IRR, and 24-month cash flow.
          </p>
        </div>
      </div>

      {/* Interactive Assumption Recalculation */}
      <Card>
        <CardHeader className="border-b border-[#EDF1F5] pb-3">
          <CardTitle>Interactive Assumption Override &amp; Instant Recalculation</CardTitle>
          <CardDescription>
            Adjust core drivers below to test how dependent financial metrics respond in real time
          </CardDescription>
        </CardHeader>
        <CardContent className="pt-4 space-y-3">
          {error && (
            <div className="rounded border border-[#C74747]/30 bg-[#C74747]/10 px-3 py-2 text-xs text-[#C74747]">
              {error}
            </div>
          )}
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-5">
            <div>
              <label className="mb-1 block text-[11px] font-medium text-[#666666]">
                Selling Price (₹/unit)
              </label>
              <Input
                type="number"
                min={0}
                value={priceOverride}
                onChange={(e) => setPriceOverride(e.target.value)}
                placeholder="Keep questionnaire"
              />
            </div>
            <div>
              <label className="mb-1 block text-[11px] font-medium text-[#666666]">
                Monthly Volume
              </label>
              <Input
                type="number"
                min={0}
                value={volumeOverride}
                onChange={(e) => setVolumeOverride(e.target.value)}
                placeholder="Keep questionnaire"
              />
            </div>
            <div>
              <label className="mb-1 block text-[11px] font-medium text-[#666666]">
                Variable Cost (₹/unit)
              </label>
              <Input
                type="number"
                min={0}
                value={varCostOverride}
                onChange={(e) => setVarCostOverride(e.target.value)}
                placeholder="Keep questionnaire"
              />
            </div>
            <div>
              <label className="mb-1 block text-[11px] font-medium text-[#666666]">
                Monthly Fixed Cost (₹)
              </label>
              <Input
                type="number"
                min={0}
                value={fixedCostOverride}
                onChange={(e) => setFixedCostOverride(e.target.value)}
                placeholder="Keep questionnaire"
              />
            </div>
            <div>
              <label className="mb-1 block text-[11px] font-medium text-[#666666]">
                Post-Ramp Growth (%/mo)
              </label>
              <Input
                type="number"
                step="0.5"
                value={growthRate}
                onChange={(e) => setGrowthRate(e.target.value)}
              />
            </div>
          </div>
          <div className="flex flex-wrap items-center gap-2 pt-1">
            <Button
              type="button"
              size="sm"
              disabled={recalculating}
              onClick={() => void handleRecalculate(false)}
            >
              <RefreshCw className="h-3.5 w-3.5" />
              {recalculating ? "Recalculating..." : "Recalculate Dependent Metrics"}
            </Button>
            <Button
              type="button"
              size="sm"
              variant="secondary"
              disabled={recalculating}
              onClick={() => void handleRecalculate(true)}
            >
              Reset to Questionnaire Baseline
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* 24-Month Cumulative Cash Flow Chart */}
      <Card>
        <CardHeader className="border-b border-[#EDF1F5] pb-3">
          <CardTitle>24-Month Cumulative Profit &amp; Cash Balance Trajectory</CardTitle>
          <CardDescription>
            Tracks capital trough, break-even month, and cumulative cash balance in INR
          </CardDescription>
        </CardHeader>
        <CardContent className="pt-4">
          {financials.cash_flow_monthly.length === 0 ? (
            <div className="flex h-60 items-center justify-center rounded border border-dashed border-[#E2E8F0] bg-[#F8FAFC] text-xs text-[#666666]">
              Insufficient revenue/expense inputs to generate 24-month cash flow projection.
            </div>
          ) : (
            <div className="h-72 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart
                  data={financials.cash_flow_monthly}
                  margin={{ top: 8, right: 12, left: 6, bottom: 0 }}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="#EDF1F5" vertical={false} />
                  <XAxis dataKey="label" tick={{ fill: "#666666", fontSize: 11 }} />
                  <YAxis
                    tickFormatter={(v) => formatCurrency(Number(v), true, displayCurrency)}
                    tick={{ fill: "#666666", fontSize: 11 }}
                    width={74}
                  />
                  <ReferenceLine y={0} stroke="#94A3B8" strokeDasharray="3 3" />
                  <Tooltip
                    formatter={(v, name) => [
                      formatCurrency(Number(v ?? 0), false, displayCurrency),
                      name === "cash_balance" ? "Cash Balance" : "Cumulative Profit",
                    ]}
                  />
                  <Area
                    type="monotone"
                    dataKey="cash_balance"
                    stroke="#0A66C2"
                    fill="#0A66C2"
                    fillOpacity={0.12}
                    strokeWidth={2}
                  />
                  <Area
                    type="monotone"
                    dataKey="cumulative_profit"
                    stroke="#26865B"
                    fill="#26865B"
                    fillOpacity={0.08}
                    strokeWidth={2}
                  />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Complete Financial Metrics Ledger */}
      <Card>
        <CardHeader className="border-b border-[#EDF1F5] pb-3">
          <CardTitle>Financial Metrics Ledger</CardTitle>
          <CardDescription>
            Calculated figures with explicit provenance and missing-variable disclosures
          </CardDescription>
        </CardHeader>
        <CardContent className="px-0 pb-0">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead className="pl-5">Metric</TableHead>
                <TableHead className="text-right">Value</TableHead>
                <TableHead>Formula</TableHead>
                <TableHead>Explanation / Missing Inputs</TableHead>
                <TableHead className="pr-5 text-right">Source</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {financials.metrics.map((m) => (
                <TableRow key={m.key}>
                  <TableCell className="pl-5 font-semibold text-[#191919]">{m.label}</TableCell>
                  <TableCell className="text-right font-semibold tabular-nums">
                    {m.status === "not_applicable"
                      ? "Not Applicable"
                      : formatMetricValue(m.value, m.unit)}
                  </TableCell>
                  <TableCell className="font-mono text-[11px] text-[#666666]">{m.formula}</TableCell>
                  <TableCell className="max-w-md text-[11.5px] text-[#666666]">
                    <div>{m.explanation}</div>
                    {m.missing_inputs.length > 0 && (
                      <div className="mt-0.5 text-[11px] text-[#C74747]">
                        Missing: {m.missing_inputs.join(", ")}
                      </div>
                    )}
                  </TableCell>
                  <TableCell className="pr-5 text-right">
                    {m.status === "calculated" ? (
                      <ProvenanceBadge
                        source={m.provenance === "user_input" ? "user_input" : "calculated"}
                      />
                    ) : m.status === "not_applicable" ? (
                      <Badge variant="outline">N/A</Badge>
                    ) : (
                      <Badge variant="warning">Missing Data</Badge>
                    )}
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>

      {/* Evidence & Assumption Ledger */}
      <Card>
        <CardHeader className="border-b border-[#EDF1F5] pb-3">
          <CardTitle>Evidence &amp; Assumption Ledger</CardTitle>
          <CardDescription>
            Tracks value, unit, information status (USER-PROVIDED, AI-ESTIMATED, UNKNOWN), method,
            and confidence for every input variable
          </CardDescription>
        </CardHeader>
        <CardContent className="px-0 pb-0">
          {financials.evidence_ledger.length === 0 ? (
            <div className="p-5 text-xs text-[#666666]">
              No evidence entries recorded yet.
            </div>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead className="pl-5">Variable</TableHead>
                  <TableHead>Value / Unit</TableHead>
                  <TableHead>Information Status</TableHead>
                  <TableHead>Method &amp; Source</TableHead>
                  <TableHead className="pr-5 text-right">Confidence</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {financials.evidence_ledger.map((e, idx) => (
                  <TableRow key={`${e.variable_key}-${idx}`}>
                    <TableCell className="pl-5 font-medium">{e.label}</TableCell>
                    <TableCell className="tabular-nums font-semibold">
                      {e.value_display} {e.unit}
                    </TableCell>
                    <TableCell>
                      <Badge
                        variant={
                          e.info_status === "USER-PROVIDED" || e.info_status === "EXTERNALLY VERIFIED"
                            ? "positive"
                            : e.info_status === "AI-ESTIMATED"
                              ? "warning"
                              : "outline"
                        }
                      >
                        {e.info_status}
                      </Badge>
                    </TableCell>
                    <TableCell className="text-xs text-[#666666]">
                      <div>
                        <strong>{e.method}</strong> · {e.source_name || "—"}
                      </div>
                      <div className="text-[11px]">{e.key_assumptions}</div>
                    </TableCell>
                    <TableCell className="pr-5 text-right">
                      <Badge variant="outline">{e.confidence}</Badge>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>

      {/* Transparent Assumptions Register */}
      <Card>
        <CardHeader className="border-b border-[#EDF1F5] pb-3">
          <CardTitle>Transparent Assumptions Register</CardTitle>
          <CardDescription>
            Every derived proxy, ramp schedule, discount rate, or override used in calculations
          </CardDescription>
        </CardHeader>
        <CardContent className="px-0 pb-0">
          {financials.assumptions_register.length === 0 ? (
            <div className="p-5 text-xs text-[#666666]">
              No secondary assumptions triggered yet.
            </div>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead className="pl-5">Assumption</TableHead>
                  <TableHead>Value</TableHead>
                  <TableHead>Origin</TableHead>
                  <TableHead className="pr-5">Disclosure Note</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {financials.assumptions_register.map((a, idx) => (
                  <TableRow key={`${a.variable}-${idx}`}>
                    <TableCell className="pl-5 font-medium">{a.label}</TableCell>
                    <TableCell className="tabular-nums font-semibold">
                      {typeof a.value === "number" ? formatNumber(a.value, 2) : a.value}
                    </TableCell>
                    <TableCell>
                      <Badge variant={a.source === "estimated" ? "warning" : "primary"}>
                        {a.source}
                      </Badge>
                    </TableCell>
                    <TableCell className="pr-5 text-xs text-[#666666]">{a.note}</TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>
    </div>
  );
}

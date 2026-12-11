"use client";

import { useEffect, useState } from "react";
import { CheckCircle2, Save } from "lucide-react";
import { useWorkspace } from "@/components/layout/app-shell";
import { ventureApi } from "@/lib/api";
import type { DisplayCurrency } from "@/lib/utils";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";

export default function SettingsPage() {
  const { displayCurrency, setDisplayCurrency, refreshWorkspaces, activeEvaluation } =
    useWorkspace();

  const [weights, setWeights] = useState<Record<string, number>>({
    market: 20,
    financial: 25,
    technical: 15,
    operational: 15,
    competitive: 15,
    risk: 10,
  });
  const [currency, setCurrency] = useState<DisplayCurrency>(displayCurrency);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    ventureApi
      .getScoringSettings()
      .then((res) => {
        setWeights(res.weights);
        setCurrency(res.display_currency);
      })
      .catch(() => {});
  }, []);

  const totalWeight = Object.values(weights).reduce((a, b) => a + b, 0);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setMessage(null);
    setError(null);
    try {
      const updated = await ventureApi.updateScoringSettings(weights, currency);
      setDisplayCurrency(updated.display_currency);
      await refreshWorkspaces(activeEvaluation?.startup.id);
      setMessage("Feasibility weights and display currency preference saved.");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to save settings.");
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="mx-auto max-w-3xl space-y-5">
      <div>
        <h1 className="text-xl font-semibold tracking-tight text-[#191919]">
          Workspace &amp; Scoring Settings
        </h1>
        <p className="mt-1 text-xs text-[#666666]">
          Configure transparent feasibility scoring weights and display currency (INR default).
        </p>
      </div>

      {error && (
        <div className="rounded-md border border-[#C74747]/30 bg-[#C74747]/10 px-4 py-2.5 text-xs text-[#C74747]">
          {error}
        </div>
      )}
      {message && (
        <div className="flex items-center gap-2 rounded-md border border-[#26865B]/30 bg-[#26865B]/10 px-4 py-2.5 text-xs text-[#26865B]">
          <CheckCircle2 className="h-4 w-4" />
          <span>{message}</span>
        </div>
      )}

      <form onSubmit={handleSave} className="space-y-5">
        <Card>
          <CardHeader className="border-b border-[#EDF1F5] pb-3">
            <CardTitle>Display Currency Preference</CardTitle>
            <CardDescription>
              Indian Rupees (₹ / en-IN) is the primary calculation and default display currency
            </CardDescription>
          </CardHeader>
          <CardContent className="pt-4">
            <select
              value={currency}
              onChange={(e) => setCurrency(e.target.value as DisplayCurrency)}
              className="h-8 w-64 rounded-md border border-[#E2E8F0] bg-white px-3 text-xs text-[#191919]"
            >
              <option value="INR">INR (₹ Indian Rupee — en-IN Default)</option>
              <option value="USD">USD ($ Approx. Display Conversion)</option>
            </select>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between border-b border-[#EDF1F5] pb-3">
            <div>
              <CardTitle>Feasibility Pillar Weights</CardTitle>
              <CardDescription>Must sum to exactly 100%</CardDescription>
            </div>
            <Badge variant={Math.abs(totalWeight - 100) <= 0.5 ? "positive" : "negative"}>
              Total: {totalWeight.toFixed(0)}%
            </Badge>
          </CardHeader>
          <CardContent className="grid grid-cols-1 gap-4 pt-4 sm:grid-cols-2">
            {[
              { key: "market", label: "Market Feasibility (%)" },
              { key: "financial", label: "Financial Feasibility (%)" },
              { key: "technical", label: "Technical Feasibility (%)" },
              { key: "operational", label: "Operational Feasibility (%)" },
              { key: "competitive", label: "Competitive Feasibility (%)" },
              { key: "risk", label: "Business Risk Posture (%)" },
            ].map((item) => (
              <div key={item.key}>
                <label className="mb-1 block text-xs font-medium text-[#191919]">
                  {item.label}
                </label>
                <Input
                  type="number"
                  min={0}
                  max={100}
                  step="1"
                  value={weights[item.key] ?? 0}
                  onChange={(e) =>
                    setWeights((prev) => ({
                      ...prev,
                      [item.key]: Number(e.target.value),
                    }))
                  }
                />
              </div>
            ))}
          </CardContent>
        </Card>

        <div className="flex justify-end">
          <Button type="submit" disabled={saving}>
            <Save className="h-3.5 w-3.5" />
            {saving ? "Saving..." : "Save Configuration"}
          </Button>
        </div>
      </form>
    </div>
  );
}

"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { ArrowLeft, ArrowRight, Check, Sparkles } from "lucide-react";
import { ventureApi } from "@/lib/api";
import { formatINRCompact, cn } from "@/lib/utils";
import { useWorkspace } from "@/components/layout/app-shell";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import type {
  ClassificationMetadata,
  IdeaClassificationResult,
} from "@/types/ventureboard";

export default function NewEvaluationPage() {
  const router = useRouter();
  const { refreshWorkspaces, setActiveEvaluationDirect } = useWorkspace();

  const [meta, setMeta] = useState<ClassificationMetadata | null>(null);
  const [step, setStep] = useState<1 | 2>(1);

  // Step 1: Beginner-friendly Business Discovery inputs
  const [startupName, setStartupName] = useState("");
  const [businessIdea, setBusinessIdea] = useState("");
  const [problemStatement, setProblemStatement] = useState("");
  const [problemUnsure, setProblemUnsure] = useState(false);
  const [intendedCustomers, setIntendedCustomers] = useState("");
  const [customersUnsure, setCustomersUnsure] = useState(false);
  const [targetGeography, setTargetGeography] = useState("India");
  const [startupStage, setStartupStage] = useState("Idea Stage");
  const [budgetUnsure, setBudgetUnsure] = useState(true);
  const [startingBudget, setStartingBudget] = useState("");
  const [assessmentMode, setAssessmentMode] = useState<"quick" | "detailed">("quick");

  // Step 2: 5-Dimension Classification State
  const [classified, setClassified] = useState<IdeaClassificationResult | null>(null);
  const [customerRels, setCustomerRels] = useState<string[]>([]);
  const [operatingModels, setOperatingModels] = useState<string[]>([]);
  const [revenueModels, setRevenueModels] = useState<string[]>([]);
  const [distributionChannels, setDistributionChannels] = useState<string[]>([]);
  const [sourcingModels, setSourcingModels] = useState<string[]>([]);

  const [analyzing, setAnalyzing] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    ventureApi
      .getClassificationMetadata()
      .then((res) => setMeta(res))
      .catch(() => {});
  }, []);

  const toggleMulti = (list: string[], value: string, setter: (v: string[]) => void) => {
    if (list.includes(value)) {
      if (list.length > 1) setter(list.filter((x) => x !== value));
    } else {
      setter([...list, value]);
    }
  };

  const handleAnalyzeIdea = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    if (businessIdea.trim().length < 5) {
      setError("Please describe your startup idea in a sentence or two so VentureBoard can classify it.");
      return;
    }
    if (!budgetUnsure && startingBudget.trim() !== "") {
      const n = Number(startingBudget);
      if (Number.isNaN(n) || n < 0) {
        setError("Starting budget must be a valid non-negative INR amount.");
        return;
      }
    }

    setAnalyzing(true);
    try {
      const res = await ventureApi.classifyIdea({
        business_idea: businessIdea,
        problem_statement: problemUnsure ? "" : problemStatement,
        intended_customers: customersUnsure ? "" : intendedCustomers,
        target_geography: targetGeography,
      });
      setClassified(res);
      setCustomerRels(res.customer_relationships);
      setOperatingModels(res.operating_models);
      setRevenueModels(res.revenue_models);
      setDistributionChannels(res.distribution_channels);
      setSourcingModels(res.sourcing_fulfilment_models);
      if (res.extracted_budget_inr && budgetUnsure) {
        setBudgetUnsure(false);
        setStartingBudget(String(res.extracted_budget_inr));
      }
      setStep(2);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not analyze business idea.");
    } finally {
      setAnalyzing(false);
    }
  };

  const handleConfirmAndStart = async () => {
    if (!classified) return;
    setSubmitting(true);
    setError(null);

    const parsedBudget =
      budgetUnsure || startingBudget.trim() === "" ? null : Number(startingBudget);

    try {
      const bundle = await ventureApi.createStartup({
        startup_name: startupName.trim(),
        business_idea: businessIdea.trim(),
        problem_statement: problemUnsure ? "" : problemStatement.trim(),
        intended_customers: customersUnsure ? "" : intendedCustomers.trim(),
        target_city_market: targetGeography.trim() || "India",
        startup_stage: startupStage,
        assessment_mode: assessmentMode,
        budget_status: parsedBudget !== null ? "known" : "not_sure",
        available_capital_inr: parsedBudget,
        industry: classified.industry,
        offering_type: classified.offering_type,
        classification: {
          customer_relationships: customerRels,
          operating_models: operatingModels,
          revenue_models: revenueModels,
          distribution_channels: distributionChannels,
          sourcing_fulfilment_models: sourcingModels,
          confirmed_by_user: true,
        },
      });
      setActiveEvaluationDirect(bundle);
      await refreshWorkspaces(bundle.startup.id);
      router.push(`/evaluations/${bundle.startup.id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to save startup profile.");
    } finally {
      setSubmitting(false);
    }
  };

  const budgetNumeric =
    !budgetUnsure && startingBudget.trim() !== "" && !Number.isNaN(Number(startingBudget))
      ? Number(startingBudget)
      : null;

  return (
    <div className="mx-auto max-w-4xl space-y-5">
      <div>
        <div className="flex flex-wrap items-center gap-2">
          <h1 className="text-xl font-semibold tracking-tight text-[#191919]">
            Business Discovery Mode
          </h1>
          <Badge variant="primary">
            {step === 1
              ? "Step 1 of 2 · Tell Us Your Idea"
              : "Step 2 of 2 · Confirm 5-D Classification"}
          </Badge>
        </div>
        <p className="mt-1 text-xs text-[#666666]">
          You bring the idea—VentureBoard discovers the business model, identifies missing facts,
          and guides you through only the highest-impact questions.
        </p>
      </div>

      {error && (
        <div className="rounded-md border border-[#C74747]/30 bg-[#C74747]/10 px-4 py-2.5 text-xs text-[#C74747]">
          {error}
        </div>
      )}

      {step === 1 && (
        <form onSubmit={handleAnalyzeIdea} className="space-y-5">
          <Card>
            <CardHeader className="border-b border-[#EDF1F5] pb-3">
              <CardTitle>1. Your Startup Idea (Plain Language)</CardTitle>
              <CardDescription>
                No finance or business jargon needed—select &ldquo;Not sure yet&rdquo; wherever
                you don&apos;t have details yet.
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4 pt-4">
              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                <div>
                  <label className="mb-1 block text-xs font-medium text-[#191919]">
                    Working Name (Optional)
                  </label>
                  <Input
                    value={startupName}
                    onChange={(e) => setStartupName(e.target.value)}
                    placeholder="e.g. GlowRoots Naturals (leave blank to auto-name)"
                  />
                </div>
                <div>
                  <label className="mb-1 block text-xs font-medium text-[#191919]">
                    Target Geographic Market *
                  </label>
                  <Input
                    required
                    value={targetGeography}
                    onChange={(e) => setTargetGeography(e.target.value)}
                    placeholder="e.g. Pan-India, Pune, Bengaluru, Tier-2 cities"
                  />
                </div>
              </div>

              <div>
                <label className="mb-1 block text-xs font-medium text-[#191919]">
                  Describe your startup idea *
                </label>
                <textarea
                  required
                  rows={3}
                  value={businessIdea}
                  onChange={(e) => setBusinessIdea(e.target.value)}
                  placeholder="Example: A D2C skincare brand selling organic Vitamin C serums directly to consumers via our own website and Instagram, manufactured by a third-party contract lab."
                  className="w-full rounded-md border border-[#E2E8F0] bg-white px-3 py-2 text-xs text-[#191919] placeholder:text-[#8C95A3] focus-visible:border-[#0A66C2] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#0A66C2]/30"
                />
              </div>

              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                <div>
                  <div className="mb-1 flex items-center justify-between">
                    <label className="text-xs font-medium text-[#191919]">
                      Problem you want to solve
                    </label>
                    <label className="inline-flex cursor-pointer items-center gap-1 text-[11px] text-[#666666]">
                      <input
                        type="checkbox"
                        checked={problemUnsure}
                        onChange={(e) => setProblemUnsure(e.target.checked)}
                        className="accent-[#0A66C2]"
                      />
                      Not sure yet
                    </label>
                  </div>
                  <Input
                    disabled={problemUnsure}
                    value={problemUnsure ? "" : problemStatement}
                    onChange={(e) => setProblemStatement(e.target.value)}
                    placeholder="e.g. Existing serums are overpriced or lack clean ingredients"
                  />
                </div>

                <div>
                  <div className="mb-1 flex items-center justify-between">
                    <label className="text-xs font-medium text-[#191919]">
                      Intended customers
                    </label>
                    <label className="inline-flex cursor-pointer items-center gap-1 text-[11px] text-[#666666]">
                      <input
                        type="checkbox"
                        checked={customersUnsure}
                        onChange={(e) => setCustomersUnsure(e.target.checked)}
                        className="accent-[#0A66C2]"
                      />
                      Not sure yet
                    </label>
                  </div>
                  <Input
                    disabled={customersUnsure}
                    value={customersUnsure ? "" : intendedCustomers}
                    onChange={(e) => setIntendedCustomers(e.target.value)}
                    placeholder="e.g. Urban consumers aged 22–38"
                  />
                </div>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="border-b border-[#EDF1F5] pb-3">
              <CardTitle>2. Current Stage, Budget &amp; Assessment Mode</CardTitle>
              <CardDescription>
                VentureBoard adapts its discovery questions to your startup stage
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4 pt-4">
              <div>
                <label className="mb-2 block text-xs font-medium text-[#191919]">
                  Where is your business right now? *
                </label>
                <div className="grid grid-cols-1 gap-2 sm:grid-cols-2 lg:grid-cols-3">
                  {(
                    meta?.startup_stages ?? [
                      {
                        value: "Idea Stage",
                        label: "Idea Stage",
                        description: "Concept only, no prototype or revenue yet.",
                      },
                      {
                        value: "Research Stage",
                        label: "Research Stage",
                        description: "Validating demand and studying competitors.",
                      },
                      {
                        value: "Prototype Stage",
                        label: "Prototype Stage",
                        description: "Building or testing an MVP or sample batch.",
                      },
                      {
                        value: "Pre-Revenue",
                        label: "Pre-Revenue",
                        description: "Preparing launch, pricing, and initial sales.",
                      },
                      {
                        value: "Early Operations",
                        label: "Early Operations",
                        description: "Active initial customers and expenses.",
                      },
                      {
                        value: "Established Business",
                        label: "Established Business",
                        description: "Ongoing revenue evaluating expansion.",
                      },
                    ]
                  ).map((stg) => {
                    const active = startupStage === stg.value;
                    return (
                      <button
                        key={stg.value}
                        type="button"
                        onClick={() => setStartupStage(stg.value)}
                        className={cn(
                          "rounded-md border p-2.5 text-left transition-colors",
                          active
                            ? "border-[#0A66C2] bg-[#0A66C2]/6"
                            : "border-[#E2E8F0] bg-white hover:bg-[#F8FAFC]"
                        )}
                      >
                        <div className="text-xs font-semibold text-[#191919]">{stg.label}</div>
                        <div className="mt-0.5 text-[11px] leading-snug text-[#666666]">
                          {stg.description}
                        </div>
                      </button>
                    );
                  })}
                </div>
              </div>

              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                <div>
                  <div className="mb-1 flex items-center justify-between">
                    <label className="text-xs font-medium text-[#191919]">
                      Approximate Starting Budget (₹ INR)
                    </label>
                    <label className="inline-flex cursor-pointer items-center gap-1 text-[11px] text-[#666666]">
                      <input
                        type="checkbox"
                        checked={budgetUnsure}
                        onChange={(e) => setBudgetUnsure(e.target.checked)}
                        className="accent-[#0A66C2]"
                      />
                      Not sure yet
                    </label>
                  </div>
                  <Input
                    type="number"
                    min={0}
                    step="any"
                    disabled={budgetUnsure}
                    value={budgetUnsure ? "" : startingBudget}
                    onChange={(e) => setStartingBudget(e.target.value)}
                    placeholder="e.g. 500000 for ₹5 lakh"
                  />
                  {budgetNumeric !== null && (
                    <p className="mt-1 text-[11px] font-medium text-[#0A66C2]">
                      {formatINRCompact(budgetNumeric)}
                    </p>
                  )}
                </div>

                <div>
                  <label className="mb-1 block text-xs font-medium text-[#191919]">
                    Assessment Mode
                  </label>
                  <div className="grid grid-cols-2 gap-2">
                    <button
                      type="button"
                      onClick={() => setAssessmentMode("quick")}
                      className={cn(
                        "rounded-md border px-3 py-2 text-left text-xs",
                        assessmentMode === "quick"
                          ? "border-[#0A66C2] bg-[#0A66C2]/6 font-semibold text-[#0A66C2]"
                          : "border-[#E2E8F0] bg-white text-[#191919]"
                      )}
                    >
                      Quick Assessment
                      <div className="text-[10.5px] font-normal text-[#666666]">
                        ~5 key discovery questions
                      </div>
                    </button>
                    <button
                      type="button"
                      onClick={() => setAssessmentMode("detailed")}
                      className={cn(
                        "rounded-md border px-3 py-2 text-left text-xs",
                        assessmentMode === "detailed"
                          ? "border-[#0A66C2] bg-[#0A66C2]/6 font-semibold text-[#0A66C2]"
                          : "border-[#E2E8F0] bg-white text-[#191919]"
                      )}
                    >
                      Detailed Assessment
                      <div className="text-[10.5px] font-normal text-[#666666]">
                        Full operational &amp; cost inputs
                      </div>
                    </button>
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>

          <div className="flex justify-end">
            <Button type="submit" size="lg" disabled={analyzing}>
              <Sparkles className="h-4 w-4" />
              {analyzing ? "Classifying Idea..." : "Analyze Idea & Identify Business Model"}
              <ArrowRight className="h-4 w-4" />
            </Button>
          </div>
        </form>
      )}

      {step === 2 && classified && (
        <div className="space-y-5">
          <Card>
            <CardHeader className="border-b border-[#EDF1F5] pb-3">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <CardTitle>Inferred Startup Profile &amp; 5-Dimension Classification</CardTitle>
                  <CardDescription>
                    Review and adjust any dimension below—all 5 dimensions can hold multiple
                    selections.
                  </CardDescription>
                </div>
                <Badge variant="primary">{classified.industry}</Badge>
              </div>
            </CardHeader>
            <CardContent className="space-y-4 pt-4 text-xs">
              <div className="rounded-md border border-[#E2E8F0] bg-[#F8FAFC] p-3 space-y-1">
                <div>
                  <strong>Offering:</strong> {classified.offering_type} ·{" "}
                  <strong>Target Market:</strong> {classified.target_market}
                </div>
                <div>
                  <strong>Value Proposition:</strong> {classified.value_proposition}
                </div>
                {classified.notes.length > 0 && (
                  <div className="text-[11px] text-[#0A66C2]">
                    {classified.notes.join(" ")}
                  </div>
                )}
              </div>

              {/* Dimension A: Customer Relationship Model */}
              <div>
                <div className="mb-1.5 font-semibold text-[#191919]">
                  A. Customer Relationship Model (Multi-select · D2C separated from C2C)
                </div>
                <div className="flex flex-wrap gap-1.5">
                  {(meta?.customer_relationships ?? []).map((opt) => {
                    const selected = customerRels.includes(opt.value);
                    return (
                      <button
                        key={opt.value}
                        type="button"
                        title={opt.description}
                        onClick={() => toggleMulti(customerRels, opt.value, setCustomerRels)}
                        className={cn(
                          "inline-flex items-center gap-1 rounded border px-2.5 py-1 text-[11.5px] font-medium transition-colors",
                          selected
                            ? "border-[#0A66C2] bg-[#0A66C2] text-white"
                            : "border-[#E2E8F0] bg-white text-[#191919] hover:bg-[#F3F6F8]"
                        )}
                      >
                        {selected && <Check className="h-3 w-3" />}
                        {opt.value}
                      </button>
                    );
                  })}
                </div>
              </div>

              {/* Dimension B: Business Operating Model */}
              <div>
                <div className="mb-1.5 font-semibold text-[#191919]">
                  B. Business Operating Model (Multi-select)
                </div>
                <div className="flex flex-wrap gap-1.5 max-h-40 overflow-y-auto p-0.5">
                  {(meta?.operating_models ?? operatingModels).map((m) => {
                    const selected = operatingModels.includes(m);
                    return (
                      <button
                        key={m}
                        type="button"
                        onClick={() => toggleMulti(operatingModels, m, setOperatingModels)}
                        className={cn(
                          "inline-flex items-center gap-1 rounded border px-2.5 py-1 text-[11.5px] font-medium transition-colors",
                          selected
                            ? "border-[#172B4D] bg-[#172B4D] text-white"
                            : "border-[#E2E8F0] bg-white text-[#191919] hover:bg-[#F3F6F8]"
                        )}
                      >
                        {selected && <Check className="h-3 w-3" />}
                        {m}
                      </button>
                    );
                  })}
                </div>
              </div>

              {/* Dimension C: Revenue & Monetisation */}
              <div>
                <div className="mb-1.5 font-semibold text-[#191919]">
                  C. Revenue &amp; Monetisation Model (Multi-select)
                </div>
                <div className="flex flex-wrap gap-1.5 max-h-36 overflow-y-auto p-0.5">
                  {(meta?.revenue_models ?? revenueModels).map((r) => {
                    const selected = revenueModels.includes(r);
                    return (
                      <button
                        key={r}
                        type="button"
                        onClick={() => toggleMulti(revenueModels, r, setRevenueModels)}
                        className={cn(
                          "inline-flex items-center gap-1 rounded border px-2.5 py-1 text-[11.5px] font-medium transition-colors",
                          selected
                            ? "border-[#26865B] bg-[#26865B] text-white"
                            : "border-[#E2E8F0] bg-white text-[#191919] hover:bg-[#F3F6F8]"
                        )}
                      >
                        {selected && <Check className="h-3 w-3" />}
                        {r}
                      </button>
                    );
                  })}
                </div>
              </div>

              {/* Dimension D: Sales & Distribution Channel */}
              <div>
                <div className="mb-1.5 font-semibold text-[#191919]">
                  D. Sales &amp; Distribution Channel (Multi-select)
                </div>
                <div className="flex flex-wrap gap-1.5">
                  {(meta?.distribution_channels ?? distributionChannels).map((d) => {
                    const selected = distributionChannels.includes(d);
                    return (
                      <button
                        key={d}
                        type="button"
                        onClick={() =>
                          toggleMulti(distributionChannels, d, setDistributionChannels)
                        }
                        className={cn(
                          "inline-flex items-center gap-1 rounded border px-2.5 py-1 text-[11.5px] font-medium transition-colors",
                          selected
                            ? "border-[#0A66C2] bg-[#0A66C2]/15 text-[#0A66C2]"
                            : "border-[#E2E8F0] bg-white text-[#191919] hover:bg-[#F3F6F8]"
                        )}
                      >
                        {selected && <Check className="h-3 w-3" />}
                        {d}
                      </button>
                    );
                  })}
                </div>
              </div>

              {/* Dimension E: Sourcing & Fulfilment Model */}
              <div>
                <div className="mb-1.5 font-semibold text-[#191919]">
                  E. Sourcing &amp; Fulfilment Model (Multi-select)
                </div>
                <div className="flex flex-wrap gap-1.5">
                  {(meta?.sourcing_fulfilment_models ?? sourcingModels).map((s) => {
                    const selected = sourcingModels.includes(s);
                    return (
                      <button
                        key={s}
                        type="button"
                        onClick={() => toggleMulti(sourcingModels, s, setSourcingModels)}
                        className={cn(
                          "inline-flex items-center gap-1 rounded border px-2.5 py-1 text-[11.5px] font-medium transition-colors",
                          selected
                            ? "border-[#0A66C2] bg-[#0A66C2]/15 text-[#0A66C2]"
                            : "border-[#E2E8F0] bg-white text-[#191919] hover:bg-[#F3F6F8]"
                        )}
                      >
                        {selected && <Check className="h-3 w-3" />}
                        {s}
                      </button>
                    );
                  })}
                </div>
              </div>
            </CardContent>
          </Card>

          <div className="flex items-center justify-between gap-3">
            <Button type="button" variant="secondary" onClick={() => setStep(1)}>
              <ArrowLeft className="h-4 w-4" />
              Back to Idea Description
            </Button>

            <Button type="button" size="lg" disabled={submitting} onClick={handleConfirmAndStart}>
              {submitting ? "Creating Profile..." : "Confirm Classification & Start Discovery"}
              <ArrowRight className="h-4 w-4" />
            </Button>
          </div>
        </div>
      )}
    </div>
  );
}

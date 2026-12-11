"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { ArrowRight, HelpCircle, Sparkles } from "lucide-react";
import { ventureApi } from "@/lib/api";
import { formatINRCompact } from "@/lib/utils";
import { useWorkspace } from "@/components/layout/app-shell";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import type { ClassificationOption, ClassificationSuggestion } from "@/types/ventureboard";

export default function NewEvaluationPage() {
  const router = useRouter();
  const { refreshWorkspaces, setActiveEvaluationDirect } = useWorkspace();

  const [typesMeta, setTypesMeta] = useState<ClassificationOption[]>([]);
  const [modelsMeta, setModelsMeta] = useState<ClassificationOption[]>([]);

  const [startupName, setStartupName] = useState("");
  const [businessIdea, setBusinessIdea] = useState("");
  const [industry, setIndustry] = useState("");
  const [country, setCountry] = useState("India");
  const [stateRegion, setStateRegion] = useState("");
  const [targetCityMarket, setTargetCityMarket] = useState("");
  const [offeringType, setOfferingType] = useState<"Product" | "Service" | "Hybrid">("Product");
  const [targetCustomerSegment, setTargetCustomerSegment] = useState("");
  const [businessType, setBusinessType] = useState<"B2B" | "B2C" | "B2B2C" | "C2C">("B2B");
  const [businessModel, setBusinessModel] = useState("SaaS");
  const [availableCapital, setAvailableCapital] = useState("");
  const [launchTimeline, setLaunchTimeline] = useState("3-6 months");

  const [suggestion, setSuggestion] = useState<ClassificationSuggestion | null>(null);
  const [suggesting, setSuggesting] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    ventureApi
      .getClassificationMetadata()
      .then((res) => {
        setTypesMeta(res.business_types);
        setModelsMeta(res.business_models);
      })
      .catch(() => {
        // Fallback metadata if offline
      });
  }, []);

  const handleSuggest = async () => {
    if (businessIdea.trim().length < 5) {
      setError("Please describe your business idea in at least a few words before requesting a suggestion.");
      return;
    }
    setSuggesting(true);
    setError(null);
    try {
      const res = await ventureApi.suggestClassification({
        business_idea: businessIdea,
        target_customer_segment: targetCustomerSegment,
        offering_type: offeringType,
      });
      setSuggestion(res);
      setBusinessType(res.suggested_business_type);
      setBusinessModel(res.suggested_business_model);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not generate classification suggestion.");
    } finally {
      setSuggesting(false);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);

    const parsedCap =
      availableCapital.trim() === "" ? null : Number(availableCapital.replace(/,/g, ""));
    if (parsedCap !== null && (Number.isNaN(parsedCap) || parsedCap < 0)) {
      setError("Available startup capital must be a valid non-negative number in INR.");
      return;
    }

    setSubmitting(true);
    try {
      const bundle = await ventureApi.createStartup({
        startup_name: startupName,
        business_idea: businessIdea,
        industry,
        country,
        state_region: stateRegion,
        target_city_market: targetCityMarket,
        offering_type: offeringType,
        target_customer_segment: targetCustomerSegment,
        business_type: businessType,
        business_model: businessModel,
        available_capital_inr: parsedCap,
        launch_timeline: launchTimeline,
      });
      setActiveEvaluationDirect(bundle);
      await refreshWorkspaces(bundle.startup.id);
      router.push(`/evaluations/${bundle.startup.id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to save startup submission.");
    } finally {
      setSubmitting(false);
    }
  };

  const capNumeric =
    availableCapital.trim() !== "" && !Number.isNaN(Number(availableCapital))
      ? Number(availableCapital)
      : null;

  return (
    <div className="mx-auto max-w-4xl space-y-5">
      <div>
        <div className="flex items-center gap-2">
          <h1 className="text-xl font-semibold tracking-tight text-[#191919]">
            New Startup Evaluation
          </h1>
          <Badge variant="primary">Step 1 of 2 · Idea Intake</Badge>
        </div>
        <p className="mt-1 text-xs text-[#666666]">
          Describe your startup idea in plain language. Next, VentureBoard will generate an adaptive
          questionnaire tailored specifically to your business model.
        </p>
      </div>

      {error && (
        <div className="rounded-md border border-[#C74747]/30 bg-[#C74747]/10 px-4 py-2.5 text-xs text-[#C74747]">
          {error}
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-5">
        {/* Core Idea & Geography */}
        <Card>
          <CardHeader className="border-b border-[#EDF1F5] pb-3">
            <CardTitle>1. Startup Concept &amp; Target Market</CardTitle>
            <CardDescription>
              Basic details about what you are building, who buys it, and where you plan to launch
            </CardDescription>
          </CardHeader>
          <CardContent className="grid grid-cols-1 gap-4 pt-4 sm:grid-cols-2">
            <div>
              <label className="mb-1 block text-xs font-medium text-[#191919]">
                Startup Name *
              </label>
              <Input
                required
                value={startupName}
                onChange={(e) => setStartupName(e.target.value)}
                placeholder="e.g. BharatCold Logistics"
              />
            </div>

            <div>
              <label className="mb-1 block text-xs font-medium text-[#191919]">
                Industry / Sector *
              </label>
              <Input
                required
                value={industry}
                onChange={(e) => setIndustry(e.target.value)}
                placeholder="e.g. AgriTech, FinTech, Packaging, Healthcare"
              />
            </div>

            <div className="sm:col-span-2">
              <label className="mb-1 block text-xs font-medium text-[#191919]">
                Business Idea Description *
              </label>
              <textarea
                required
                rows={3}
                value={businessIdea}
                onChange={(e) => setBusinessIdea(e.target.value)}
                placeholder="Explain what problem you solve, how your product/service works, and how you plan to charge customers..."
                className="w-full rounded-md border border-[#E2E8F0] bg-white px-3 py-2 text-xs text-[#191919] placeholder:text-[#8C95A3] focus-visible:border-[#0A66C2] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#0A66C2]/30"
              />
            </div>

            <div>
              <label className="mb-1 block text-xs font-medium text-[#191919]">
                Product or Service Offering *
              </label>
              <select
                value={offeringType}
                onChange={(e) =>
                  setOfferingType(e.target.value as "Product" | "Service" | "Hybrid")
                }
                className="h-8 w-full rounded-md border border-[#E2E8F0] bg-white px-3 text-xs text-[#191919] focus-visible:border-[#0A66C2] focus-visible:outline-none"
              >
                <option value="Product">Product (Software, Physical Goods, Platform)</option>
                <option value="Service">Service (Consulting, Agency, Skilled Delivery)</option>
                <option value="Hybrid">Hybrid (Product + Implementation / Support)</option>
              </select>
            </div>

            <div>
              <label className="mb-1 block text-xs font-medium text-[#191919]">
                Target Customer Segment *
              </label>
              <Input
                required
                value={targetCustomerSegment}
                onChange={(e) => setTargetCustomerSegment(e.target.value)}
                placeholder="e.g. Kirana stores, D2C apparel brands, working professionals"
              />
            </div>

            <div>
              <label className="mb-1 block text-xs font-medium text-[#191919]">
                Country *
              </label>
              <Input
                required
                value={country}
                onChange={(e) => setCountry(e.target.value)}
                placeholder="India"
              />
            </div>

            <div>
              <label className="mb-1 block text-xs font-medium text-[#191919]">
                State or Region *
              </label>
              <Input
                required
                value={stateRegion}
                onChange={(e) => setStateRegion(e.target.value)}
                placeholder="e.g. Maharashtra, Karnataka, Delhi NCR"
              />
            </div>

            <div>
              <label className="mb-1 block text-xs font-medium text-[#191919]">
                Target City or Geographic Market *
              </label>
              <Input
                required
                value={targetCityMarket}
                onChange={(e) => setTargetCityMarket(e.target.value)}
                placeholder="e.g. Pune, Bengaluru, Tier-2 cities across West India"
              />
            </div>

            <div>
              <label className="mb-1 block text-xs font-medium text-[#191919]">
                Expected Launch Timeline *
              </label>
              <select
                value={launchTimeline}
                onChange={(e) => setLaunchTimeline(e.target.value)}
                className="h-8 w-full rounded-md border border-[#E2E8F0] bg-white px-3 text-xs text-[#191919] focus-visible:border-[#0A66C2] focus-visible:outline-none"
              >
                <option value="Immediate (< 1 month)">Immediate (&lt; 1 month)</option>
                <option value="1-3 months">1–3 months</option>
                <option value="3-6 months">3–6 months</option>
                <option value="6-12 months">6–12 months</option>
                <option value="12+ months">12+ months</option>
              </select>
            </div>
          </CardContent>
        </Card>

        {/* Classification & Capital */}
        <Card>
          <CardHeader className="flex flex-row flex-wrap items-center justify-between gap-2 border-b border-[#EDF1F5] pb-3">
            <div>
              <CardTitle>2. Business Classification &amp; Initial Capital (INR)</CardTitle>
              <CardDescription>
                Unsure about business terms? Click Suggest Classification to get plain-English
                guidance from your description.
              </CardDescription>
            </div>
            <Button
              type="button"
              variant="secondary"
              size="sm"
              onClick={handleSuggest}
              disabled={suggesting}
            >
              <Sparkles className="h-3.5 w-3.5 text-[#0A66C2]" />
              {suggesting ? "Analyzing..." : "Suggest Type & Model"}
            </Button>
          </CardHeader>

          <CardContent className="space-y-4 pt-4">
            {suggestion && (
              <div className="rounded-md border border-[#0A66C2]/25 bg-[#0A66C2]/5 p-3 text-xs text-[#191919]">
                <div className="font-semibold text-[#0A66C2]">
                  Suggested Classification: {suggestion.suggested_business_type} ·{" "}
                  {suggestion.suggested_business_model}
                </div>
                <p className="mt-1 text-[11.5px] text-[#666666]">
                  <strong>Why {suggestion.suggested_business_type}:</strong>{" "}
                  {suggestion.business_type_reason}
                </p>
                <p className="mt-0.5 text-[11.5px] text-[#666666]">
                  <strong>Why {suggestion.suggested_business_model}:</strong>{" "}
                  {suggestion.business_model_reason}
                </p>
              </div>
            )}

            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
              <div>
                <label className="mb-1 block text-xs font-medium text-[#191919]">
                  Business Type *
                </label>
                <select
                  value={businessType}
                  onChange={(e) =>
                    setBusinessType(e.target.value as "B2B" | "B2C" | "B2B2C" | "C2C")
                  }
                  className="h-8 w-full rounded-md border border-[#E2E8F0] bg-white px-3 text-xs text-[#191919]"
                >
                  {(typesMeta.length > 0
                    ? typesMeta
                    : [
                        { value: "B2B", label: "B2B (Business-to-Business)", description: "" },
                        { value: "B2C", label: "B2C (Business-to-Consumer)", description: "" },
                        {
                          value: "B2B2C",
                          label: "B2B2C (Business-to-Business-to-Consumer)",
                          description: "",
                        },
                        { value: "C2C", label: "C2C (Consumer-to-Consumer)", description: "" },
                      ]
                  ).map((opt) => (
                    <option key={opt.value} value={opt.value}>
                      {opt.label}
                    </option>
                  ))}
                </select>
                {typesMeta.find((t) => t.value === businessType)?.description && (
                  <p className="mt-1 flex items-start gap-1 text-[11px] text-[#666666]">
                    <HelpCircle className="mt-0.5 h-3 w-3 shrink-0 text-[#8C95A3]" />
                    <span>{typesMeta.find((t) => t.value === businessType)?.description}</span>
                  </p>
                )}
              </div>

              <div>
                <label className="mb-1 block text-xs font-medium text-[#191919]">
                  Business Model *
                </label>
                <select
                  value={businessModel}
                  onChange={(e) => setBusinessModel(e.target.value)}
                  className="h-8 w-full rounded-md border border-[#E2E8F0] bg-white px-3 text-xs text-[#191919]"
                >
                  {(modelsMeta.length > 0
                    ? modelsMeta
                    : [
                        "SaaS",
                        "Manufacturing",
                        "Marketplace",
                        "E-commerce",
                        "Subscription",
                        "Service-based",
                        "Licensing",
                        "Advertising",
                        "Transaction-based",
                        "Other",
                      ].map((m) => ({ value: m, label: m, description: "" }))
                  ).map((opt) => (
                    <option key={opt.value} value={opt.value}>
                      {opt.label}
                    </option>
                  ))}
                </select>
                {modelsMeta.find((m) => m.value === businessModel)?.description && (
                  <p className="mt-1 flex items-start gap-1 text-[11px] text-[#666666]">
                    <HelpCircle className="mt-0.5 h-3 w-3 shrink-0 text-[#8C95A3]" />
                    <span>{modelsMeta.find((m) => m.value === businessModel)?.description}</span>
                  </p>
                )}
              </div>

              <div className="sm:col-span-2">
                <label className="mb-1 block text-xs font-medium text-[#191919]">
                  Available Startup Capital (₹ INR)
                </label>
                <Input
                  type="number"
                  min={0}
                  step="any"
                  value={availableCapital}
                  onChange={(e) => setAvailableCapital(e.target.value)}
                  placeholder="e.g. 1200000 for ₹12 lakh (leave blank if unsure)"
                />
                <p className="mt-1 text-[11px] text-[#666666]">
                  {capNumeric !== null
                    ? `Formatted: ${formatINRCompact(capNumeric)} (Indian Rupee en-IN)`
                    : "Total initial savings, grants, or seed funds available at launch."}
                </p>
              </div>
            </div>
          </CardContent>
        </Card>

        <div className="flex items-center justify-end gap-3">
          <Button type="submit" size="lg" disabled={submitting}>
            {submitting ? "Creating Startup..." : "Continue to Adaptive Questionnaire"}
            <ArrowRight className="h-4 w-4" />
          </Button>
        </div>
      </form>
    </div>
  );
}

"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import {
  AlertCircle,
  ArrowLeft,
  ArrowRight,
  CheckCircle2,
  Compass,
  HelpCircle,
  ListChecks,
  Sparkles,
} from "lucide-react";
import { ventureApi } from "@/lib/api";
import { formatINRCompact } from "@/lib/utils";
import { useWorkspace } from "@/components/layout/app-shell";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Progress } from "@/components/ui/progress";
import type {
  AdaptiveQuestion,
  BusinessClassification,
  QuestionAnswerValue,
  QuestionnaireSummary,
} from "@/types/ventureboard";

export function AdaptiveQuestionnaire({ startupId }: { startupId: string }) {
  const router = useRouter();
  const { refreshWorkspaces, setActiveEvaluationDirect } = useWorkspace();

  const [startupName, setStartupName] = useState("");
  const [startupStage, setStartupStage] = useState("");
  const [assessmentMode, setAssessmentMode] = useState<"quick" | "detailed">("quick");
  const [classification, setClassification] = useState<BusinessClassification | null>(null);
  const [questions, setQuestions] = useState<AdaptiveQuestion[]>([]);
  const [answers, setAnswers] = useState<Record<string, QuestionAnswerValue>>({});
  const [summary, setSummary] = useState<QuestionnaireSummary | null>(null);

  const [viewMode, setViewMode] = useState<"interview" | "all">("interview");
  const [currentIndex, setCurrentIndex] = useState(0);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [researching, setResearching] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    ventureApi
      .getQuestionnaire(startupId)
      .then((data) => {
        if (!active) return;
        setStartupName(data.startup_name);
        setStartupStage(data.startup_stage);
        setAssessmentMode(data.assessment_mode);
        setClassification(data.classification);
        setQuestions(data.questions);
        setAnswers(data.answers ?? {});
        setSummary(data.summary);
        setError(null);
      })
      .catch((err) => {
        if (!active) return;
        setError(err instanceof Error ? err.message : "Failed to load discovery session.");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [startupId]);

  const switchMode = async (mode: "quick" | "detailed") => {
    setError(null);
    try {
      const data = await ventureApi.getQuestionnaire(startupId, mode);
      setAssessmentMode(data.assessment_mode);
      setQuestions(data.questions);
      setAnswers(data.answers ?? {});
      setSummary(data.summary);
      setCurrentIndex(0);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not switch assessment mode.");
    }
  };

  const visibleQuestions = questions.filter((q) => {
    if (!q.depends_on) return true;
    const dep = answers[q.depends_on.question_id];
    return dep?.value === q.depends_on.equals;
  });

  const safeIndex = Math.min(currentIndex, Math.max(0, visibleQuestions.length - 1));
  const activeQuestion = visibleQuestions[safeIndex];

  const updateAnswer = (qid: string, nextVal: QuestionAnswerValue) => {
    setAnswers((prev) => ({
      ...prev,
      [qid]: nextVal,
    }));
    setNotice(null);
  };

  const persistAnswers = async (
    nextAnswers: Record<string, QuestionAnswerValue>,
    markCompleted: boolean,
    advance = false
  ) => {
    setSaving(true);
    setError(null);
    setNotice(null);
    try {
      const bundle = await ventureApi.saveQuestionnaire(
        startupId,
        nextAnswers,
        markCompleted,
        assessmentMode
      );
      setQuestions(bundle.questions);
      setAnswers(bundle.startup.questionnaire_answers ?? nextAnswers);
      setSummary(bundle.questionnaire_summary);
      setActiveEvaluationDirect(bundle);
      await refreshWorkspaces(bundle.startup.id);

      if (markCompleted) {
        router.push("/");
        return;
      }
      if (advance && safeIndex < visibleQuestions.length - 1) {
        setCurrentIndex(safeIndex + 1);
      } else {
        setNotice("Response saved. Independent indicators and calculations updated.");
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Validation or save failed.");
    } finally {
      setSaving(false);
    }
  };

  const handleResearchForMe = async (questionId?: string) => {
    setResearching(true);
    setError(null);
    setNotice(null);
    try {
      const res = await ventureApi.researchMissingQuestions(startupId, questionId);
      setQuestions(res.questions);
      setAnswers(res.startup.questionnaire_answers ?? {});
      setSummary(res.questionnaire_summary);
      setActiveEvaluationDirect(res);
      await refreshWorkspaces(res.startup.id);

      if (questionId && safeIndex < visibleQuestions.length - 1) {
        setCurrentIndex(safeIndex + 1);
      }
      setNotice(
        res.research_applied.length > 0
          ? `Applied ${res.research_applied.length} clearly labelled AI-ESTIMATED benchmark(s) in the Evidence Ledger.`
          : "Question marked for research; no reliable benchmark available yet."
      );
    } catch (err) {
      setError(err instanceof Error ? err.message : "Research fallback failed.");
    } finally {
      setResearching(false);
    }
  };

  if (loading) {
    return (
      <div className="rounded-lg border border-[#E2E8F0] bg-white p-8 text-center text-xs text-[#666666]">
        Loading Business Discovery interview...
      </div>
    );
  }

  const renderInputControl = (q: AdaptiveQuestion) => {
    const entry = answers[q.id] ?? { value: null, answer_text: "", is_unknown: false };
    const isUnknown = Boolean(entry.is_unknown) || entry.status === "UNKNOWN";
    const isAiEst = entry.status === "AI-ESTIMATED";
    const textVal = entry.answer_text ?? (entry.value !== null && entry.value !== undefined ? String(entry.value) : "");
    const numPreview =
      q.input_type === "currency_inr" &&
      !isUnknown &&
      entry.value !== null &&
      entry.value !== undefined &&
      !Number.isNaN(Number(entry.value))
        ? formatINRCompact(Number(entry.value))
        : null;

    return (
      <div className="space-y-3">
        {q.suggested_answers && q.suggested_answers.length > 0 && (
          <div className="flex flex-wrap items-center gap-1.5">
            <span className="text-[11px] font-medium text-[#666666]">Suggested ranges:</span>
            {q.suggested_answers.map((s) => (
              <button
                key={s}
                type="button"
                onClick={() =>
                  updateAnswer(q.id, {
                    value: null,
                    answer_text: s,
                    is_unknown: false,
                    status: "USER-PROVIDED",
                  })
                }
                className="rounded border border-[#E2E8F0] bg-[#F8FAFC] px-2 py-0.5 text-[11px] text-[#191919] hover:border-[#0A66C2] hover:text-[#0A66C2]"
              >
                {s}
              </button>
            ))}
          </div>
        )}

        {q.input_type === "boolean" ? (
          <div className="flex items-center gap-2">
            {[
              { label: "Yes", val: true },
              { label: "No", val: false },
            ].map((opt) => (
              <Button
                key={opt.label}
                type="button"
                size="sm"
                variant={entry.value === opt.val ? "default" : "secondary"}
                onClick={() =>
                  updateAnswer(q.id, {
                    value: opt.val,
                    answer_text: opt.label,
                    is_unknown: false,
                    status: "USER-PROVIDED",
                  })
                }
              >
                {opt.label}
              </Button>
            ))}
          </div>
        ) : q.input_type === "select" && q.options ? (
          <select
            disabled={isUnknown}
            value={String(entry.value ?? "")}
            onChange={(e) =>
              updateAnswer(q.id, {
                value: e.target.value,
                answer_text: e.target.value,
                is_unknown: false,
                status: "USER-PROVIDED",
              })
            }
            className="h-9 w-full max-w-md rounded-md border border-[#E2E8F0] bg-white px-3 text-xs text-[#191919] disabled:opacity-50"
          >
            <option value="">Select an option...</option>
            {q.options.map((opt) => (
              <option key={opt} value={opt}>
                {opt}
              </option>
            ))}
          </select>
        ) : (
          <div className="flex flex-wrap items-center gap-3">
            <div className="w-full max-w-md">
              <Input
                type="text"
                disabled={isUnknown}
                value={isUnknown ? "" : textVal}
                placeholder={`Enter value or natural text (e.g. ${q.suggested_answers?.[0] ?? q.unit})`}
                onChange={(e) => {
                  const raw = e.target.value;
                  const numericCandidate =
                    raw.trim() !== "" && !Number.isNaN(Number(raw)) ? Number(raw) : null;
                  updateAnswer(q.id, {
                    value: numericCandidate,
                    answer_text: raw,
                    is_unknown: false,
                    status: "USER-PROVIDED",
                  });
                }}
              />
            </div>
            {numPreview && (
              <span className="text-xs font-semibold text-[#0A66C2] tabular-nums">{numPreview}</span>
            )}
            {isAiEst && <Badge variant="warning">AI-ESTIMATED Benchmark</Badge>}
            {isUnknown && <Badge variant="outline">Marked Unknown</Badge>}
          </div>
        )}
      </div>
    );
  };

  return (
    <div className="mx-auto max-w-4xl space-y-5">
      {/* Header & Mode Controls */}
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <div className="flex flex-wrap items-center gap-2">
            <h1 className="text-xl font-semibold tracking-tight text-[#191919]">
              Business Discovery — {startupName}
            </h1>
            <Badge variant="outline">{startupStage}</Badge>
            {classification?.customer_relationships.map((c) => (
              <Badge key={c} variant="primary">
                {c}
              </Badge>
            ))}
          </div>
          <p className="mt-1 text-xs text-[#666666]">
            {classification?.operating_models.join(" · ")} — answer what you know, mark{" "}
            <em>I don&apos;t know</em>, or let VentureBoard estimate preliminary benchmarks.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <Button
            type="button"
            size="sm"
            variant={assessmentMode === "quick" ? "default" : "secondary"}
            onClick={() => void switchMode("quick")}
          >
            Quick (~5 Qs)
          </Button>
          <Button
            type="button"
            size="sm"
            variant={assessmentMode === "detailed" ? "default" : "secondary"}
            onClick={() => void switchMode("detailed")}
          >
            Detailed
          </Button>
          <Button
            type="button"
            size="sm"
            variant="secondary"
            onClick={() => setViewMode(viewMode === "interview" ? "all" : "interview")}
          >
            {viewMode === "interview" ? (
              <>
                <ListChecks className="h-3.5 w-3.5" />
                View All ({visibleQuestions.length})
              </>
            ) : (
              <>
                <Compass className="h-3.5 w-3.5" />
                Guided Mode
              </>
            )}
          </Button>
        </div>
      </div>

      {/* Three Independent Readiness Indicators */}
      {summary && (
        <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
          <Card>
            <CardContent className="p-3.5 space-y-1.5">
              <div className="flex items-center justify-between text-xs">
                <span className="font-medium text-[#666666]">Information Completeness</span>
                <span className="font-semibold tabular-nums text-[#191919]">
                  {summary.information_completeness_pct}% ({summary.answered_count}/{summary.total_questions})
                </span>
              </div>
              <Progress value={summary.information_completeness_pct} indicatorColor="#0A66C2" />
              <p className="text-[10.5px] text-[#8C95A3]">Confirmed user-provided answers only</p>
            </CardContent>
          </Card>

          <Card>
            <CardContent className="p-3.5 space-y-1.5">
              <div className="flex items-center justify-between text-xs">
                <span className="font-medium text-[#666666]">Evidence Quality</span>
                <span className="font-semibold tabular-nums text-[#191919]">
                  {summary.evidence_quality_pct}%
                </span>
              </div>
              <Progress value={summary.evidence_quality_pct} indicatorColor="#26865B" />
              <p className="text-[10.5px] text-[#8C95A3]">
                Weighted reliability across user inputs vs. AI estimates
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardContent className="p-3.5 space-y-1.5">
              <div className="flex items-center justify-between text-xs">
                <span className="font-medium text-[#666666]">Research Coverage</span>
                <span className="font-semibold tabular-nums text-[#191919]">
                  {summary.research_coverage_pct}%
                </span>
              </div>
              <Progress value={summary.research_coverage_pct} indicatorColor="#D69E36" />
              <p className="text-[10.5px] text-[#8C95A3]">
                {summary.estimated_count} AI-estimated · {summary.unknown_count} unknown
              </p>
            </CardContent>
          </Card>
        </div>
      )}

      {error && (
        <div className="flex items-start gap-2 rounded-md border border-[#C74747]/30 bg-[#C74747]/10 px-4 py-2.5 text-xs text-[#C74747]">
          <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {notice && (
        <div className="flex items-start gap-2 rounded-md border border-[#26865B]/30 bg-[#26865B]/10 px-4 py-2.5 text-xs text-[#26865B]">
          <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0" />
          <span>{notice}</span>
        </div>
      )}

      {/* Guided One-Question-At-A-Time Interview */}
      {viewMode === "interview" && activeQuestion && (
        <Card>
          <CardHeader className="border-b border-[#EDF1F5] pb-3">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <Badge variant="outline">
                Question {safeIndex + 1} of {visibleQuestions.length} · {activeQuestion.section}
              </Badge>
              <Badge variant="outline">{activeQuestion.unit}</Badge>
            </div>
            <CardTitle className="pt-2 text-base">{activeQuestion.label}</CardTitle>
            <CardDescription>{activeQuestion.explanation}</CardDescription>
          </CardHeader>

          <CardContent className="pt-4 space-y-4">
            <div className="flex items-start gap-2 rounded-md border border-[#0A66C2]/20 bg-[#0A66C2]/5 px-3 py-2.5 text-xs text-[#172B4D]">
              <HelpCircle className="mt-0.5 h-4 w-4 shrink-0 text-[#0A66C2]" />
              <div>
                <strong>Why this matters:</strong> {activeQuestion.why_it_matters}
              </div>
            </div>

            {renderInputControl(activeQuestion)}

            <div className="flex flex-wrap items-center justify-between gap-3 border-t border-[#EDF1F5] pt-4">
              <div className="flex flex-wrap items-center gap-2">
                <Button
                  type="button"
                  size="sm"
                  variant="secondary"
                  disabled={safeIndex === 0}
                  onClick={() => setCurrentIndex(Math.max(0, safeIndex - 1))}
                >
                  <ArrowLeft className="h-3.5 w-3.5" />
                  Previous
                </Button>
                <Button
                  type="button"
                  size="sm"
                  variant="secondary"
                  disabled={saving}
                  onClick={() => {
                    const updated = {
                      ...answers,
                      [activeQuestion.id]: {
                        value: null,
                        answer_text: "",
                        is_unknown: true,
                        status: "UNKNOWN" as const,
                      },
                    };
                    setAnswers(updated);
                    void persistAnswers(updated, false, true);
                  }}
                >
                  I don&apos;t know
                </Button>
                {activeQuestion.allow_research && (
                  <Button
                    type="button"
                    size="sm"
                    variant="secondary"
                    disabled={researching}
                    onClick={() => void handleResearchForMe(activeQuestion.id)}
                  >
                    <Sparkles className="h-3.5 w-3.5 text-[#D69E36]" />
                    {researching ? "Estimating..." : "Research this for me"}
                  </Button>
                )}
              </div>

              <div className="flex items-center gap-2">
                {safeIndex < visibleQuestions.length - 1 ? (
                  <Button
                    type="button"
                    size="sm"
                    disabled={saving}
                    onClick={() => void persistAnswers(answers, false, true)}
                  >
                    Save &amp; Next
                    <ArrowRight className="h-3.5 w-3.5" />
                  </Button>
                ) : (
                  <Button
                    type="button"
                    size="sm"
                    disabled={saving}
                    onClick={() => void persistAnswers(answers, true, false)}
                  >
                    <CheckCircle2 className="h-3.5 w-3.5" />
                    {saving ? "Evaluating..." : "Complete & View Dashboard"}
                  </Button>
                )}
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Full Review / Edit All Mode */}
      {viewMode === "all" && (
        <div className="space-y-4">
          {visibleQuestions.map((q, idx) => (
            <Card key={q.id}>
              <CardHeader className="border-b border-[#EDF1F5] pb-3">
                <div className="flex items-center justify-between gap-2">
                  <CardTitle className="text-sm">
                    {idx + 1}. {q.label}
                  </CardTitle>
                  <Badge variant="outline">{q.unit}</Badge>
                </div>
                <CardDescription>{q.why_it_matters}</CardDescription>
              </CardHeader>
              <CardContent className="pt-3 space-y-3">
                {renderInputControl(q)}
                <div className="flex flex-wrap gap-2">
                  <Button
                    type="button"
                    size="sm"
                    variant="secondary"
                    onClick={() =>
                      updateAnswer(q.id, {
                        value: null,
                        answer_text: "",
                        is_unknown: true,
                        status: "UNKNOWN",
                      })
                    }
                  >
                    Mark Unknown
                  </Button>
                  {q.allow_research && (
                    <Button
                      type="button"
                      size="sm"
                      variant="secondary"
                      disabled={researching}
                      onClick={() => void handleResearchForMe(q.id)}
                    >
                      Research this for me
                    </Button>
                  )}
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}

      {/* Bottom Action Bar */}
      <div className="flex flex-wrap items-center justify-between gap-3 pb-4">
        <Button
          type="button"
          variant="secondary"
          disabled={researching}
          onClick={() => void handleResearchForMe(undefined)}
        >
          <Sparkles className="h-3.5 w-3.5 text-[#D69E36]" />
          Estimate Missing Gaps &amp; Preview
        </Button>

        <Button
          type="button"
          disabled={saving}
          onClick={() => void persistAnswers(answers, true, false)}
        >
          <CheckCircle2 className="h-4 w-4" />
          {saving ? "Calculating..." : "Save & Open Feasibility Dashboard"}
        </Button>
      </div>
    </div>
  );
}

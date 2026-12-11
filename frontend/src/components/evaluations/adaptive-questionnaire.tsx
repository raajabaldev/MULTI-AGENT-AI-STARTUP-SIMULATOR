"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { AlertCircle, CheckCircle2, HelpCircle, Save } from "lucide-react";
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
  QuestionAnswerValue,
  QuestionnaireSummary,
} from "@/types/ventureboard";

export function AdaptiveQuestionnaire({ startupId }: { startupId: string }) {
  const router = useRouter();
  const { refreshWorkspaces, setActiveEvaluationDirect } = useWorkspace();

  const [startupName, setStartupName] = useState("");
  const [businessType, setBusinessType] = useState("");
  const [businessModel, setBusinessModel] = useState("");
  const [questions, setQuestions] = useState<AdaptiveQuestion[]>([]);
  const [answers, setAnswers] = useState<Record<string, QuestionAnswerValue>>({});
  const [summary, setSummary] = useState<QuestionnaireSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [savedNotice, setSavedNotice] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    ventureApi
      .getQuestionnaire(startupId)
      .then((data) => {
        if (!active) return;
        setStartupName(data.startup_name);
        setBusinessType(data.business_type);
        setBusinessModel(data.business_model);
        setQuestions(data.questions);
        setAnswers(data.answers ?? {});
        setSummary(data.summary);
        setError(null);
      })
      .catch((err) => {
        if (!active) return;
        setError(err instanceof Error ? err.message : "Failed to load adaptive questionnaire.");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [startupId]);

  const updateAnswer = (qid: string, nextVal: QuestionAnswerValue) => {
    setAnswers((prev) => ({
      ...prev,
      [qid]: nextVal,
    }));
    setSavedNotice(null);
  };

  // Evaluate conditional visibility client-side immediately as answers change
  const visibleQuestions = questions.filter((q) => {
    if (!q.depends_on) return true;
    const dep = answers[q.depends_on.question_id];
    const val = dep?.value;
    return val === q.depends_on.equals;
  });

  // Group by section
  const sections = Array.from(new Set(visibleQuestions.map((q) => q.section)));

  const handleSave = async (markCompleted: boolean) => {
    setSaving(true);
    setError(null);
    setSavedNotice(null);
    try {
      const bundle = await ventureApi.saveQuestionnaire(startupId, answers, markCompleted);
      setQuestions(bundle.questions);
      setSummary(bundle.questionnaire_summary);
      setActiveEvaluationDirect(bundle);
      await refreshWorkspaces(bundle.startup.id);

      if (markCompleted) {
        router.push("/");
      } else {
        setSavedNotice("Progress saved and financial/economic calculations updated.");
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Validation or save error.");
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <div className="rounded-lg border border-[#E2E8F0] bg-white p-8 text-center text-xs text-[#666666]">
        Loading adaptive questionnaire...
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-4xl space-y-5">
      {/* Header & Coverage Progress */}
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <div className="flex flex-wrap items-center gap-2">
            <h1 className="text-xl font-semibold tracking-tight text-[#191919]">
              Adaptive Questionnaire — {startupName}
            </h1>
            <Badge variant="outline">{businessType}</Badge>
            <Badge variant="primary">{businessModel}</Badge>
          </div>
          <p className="mt-1 text-xs text-[#666666]">
            Questions below are tailored specifically to a <strong>{businessModel}</strong> model.
            Mark any unavailable figure as <em>Unknown</em> rather than guessing.
          </p>
        </div>
      </div>

      {summary && (
        <Card>
          <CardContent className="pt-4 pb-4 space-y-2.5">
            <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
              <span className="font-semibold text-[#191919]">
                Completion: {summary.answered_count}/{summary.total_questions} answered (
                {summary.completion_pct}%)
              </span>
              <div className="flex flex-wrap items-center gap-2">
                <Badge variant={summary.missing_required_count === 0 ? "positive" : "warning"}>
                  Core Math Coverage: {summary.core_math_coverage_pct}%
                </Badge>
                {summary.unknown_count > 0 && (
                  <Badge variant="outline">{summary.unknown_count} Marked Unknown</Badge>
                )}
              </div>
            </div>
            <Progress
              value={summary.completion_pct}
              indicatorColor={summary.core_math_coverage_pct === 100 ? "#26865B" : "#0A66C2"}
            />
            {summary.warnings.length > 0 && (
              <div className="rounded border border-[#D69E36]/35 bg-[#FFFBEB] px-3 py-2 text-xs text-[#7C5811]">
                {summary.warnings.map((w) => (
                  <div key={w}>{w}</div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>
      )}

      {error && (
        <div className="flex items-start gap-2 rounded-md border border-[#C74747]/30 bg-[#C74747]/10 px-4 py-2.5 text-xs text-[#C74747]">
          <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {savedNotice && (
        <div className="flex items-start gap-2 rounded-md border border-[#26865B]/30 bg-[#26865B]/10 px-4 py-2.5 text-xs text-[#26865B]">
          <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0" />
          <span>{savedNotice}</span>
        </div>
      )}

      {sections.map((sectionName) => (
        <Card key={sectionName}>
          <CardHeader className="border-b border-[#EDF1F5] pb-3">
            <CardTitle>{sectionName}</CardTitle>
            <CardDescription>
              {visibleQuestions.filter((q) => q.section === sectionName).length} adaptive inputs
            </CardDescription>
          </CardHeader>
          <CardContent className="divide-y divide-[#EDF1F5] pt-2">
            {visibleQuestions
              .filter((q) => q.section === sectionName)
              .map((q) => {
                const entry = answers[q.id] ?? { value: "", is_unknown: false };
                const isUnknown = Boolean(entry.is_unknown);
                const rawVal = entry.value ?? "";
                const numPreview =
                  q.input_type === "currency_inr" &&
                  !isUnknown &&
                  rawVal !== "" &&
                  !Number.isNaN(Number(rawVal))
                    ? formatINRCompact(Number(rawVal))
                    : null;

                return (
                  <div key={q.id} className="py-4 first:pt-2 last:pb-2">
                    <div className="flex flex-wrap items-start justify-between gap-2">
                      <label className="text-xs font-semibold text-[#191919]">
                        {q.label}{" "}
                        {q.required_for_core_math && (
                          <span className="text-[#0A66C2]">(Core calculation)</span>
                        )}
                      </label>
                      <Badge variant="outline">{q.unit}</Badge>
                    </div>

                    <p className="mt-1 flex items-start gap-1.5 text-[11.5px] text-[#666666]">
                      <HelpCircle className="mt-0.5 h-3.5 w-3.5 shrink-0 text-[#8C95A3]" />
                      <span>{q.explanation}</span>
                    </p>

                    <div className="mt-2.5 flex flex-wrap items-center gap-3">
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
                              variant={rawVal === opt.val ? "default" : "secondary"}
                              disabled={isUnknown}
                              onClick={() =>
                                updateAnswer(q.id, { value: opt.val, is_unknown: false })
                              }
                            >
                              {opt.label}
                            </Button>
                          ))}
                        </div>
                      ) : q.input_type === "select" && q.options ? (
                        <select
                          disabled={isUnknown}
                          value={String(rawVal)}
                          onChange={(e) =>
                            updateAnswer(q.id, { value: e.target.value, is_unknown: false })
                          }
                          className="h-8 w-44 rounded-md border border-[#E2E8F0] bg-white px-3 text-xs text-[#191919] disabled:opacity-50"
                        >
                          <option value="">Select score...</option>
                          {q.options.map((opt) => (
                            <option key={opt} value={opt}>
                              {opt} / 5
                            </option>
                          ))}
                        </select>
                      ) : (
                        <div className="w-64">
                          <Input
                            type="number"
                            step="any"
                            min={q.min_value ?? undefined}
                            max={q.max_value ?? undefined}
                            disabled={isUnknown}
                            value={isUnknown ? "" : String(rawVal)}
                            placeholder={q.placeholder}
                            onChange={(e) =>
                              updateAnswer(q.id, {
                                value: e.target.value === "" ? null : Number(e.target.value),
                                is_unknown: false,
                              })
                            }
                          />
                        </div>
                      )}

                      {q.allow_unknown && (
                        <label className="inline-flex cursor-pointer items-center gap-1.5 text-xs text-[#666666]">
                          <input
                            type="checkbox"
                            checked={isUnknown}
                            onChange={(e) =>
                              updateAnswer(q.id, {
                                value: e.target.checked ? null : rawVal,
                                is_unknown: e.target.checked,
                              })
                            }
                            className="h-3.5 w-3.5 rounded border-[#CBD5E1] accent-[#0A66C2]"
                          />
                          <span>Mark as Unknown</span>
                        </label>
                      )}

                      {numPreview && (
                        <span className="text-xs font-medium text-[#0A66C2] tabular-nums">
                          {numPreview}
                        </span>
                      )}
                    </div>
                  </div>
                );
              })}
          </CardContent>
        </Card>
      ))}

      <div className="flex flex-wrap items-center justify-end gap-3 pb-4">
        <Button
          type="button"
          variant="secondary"
          size="lg"
          disabled={saving}
          onClick={() => void handleSave(false)}
        >
          <Save className="h-4 w-4" />
          Save Progress
        </Button>
        <Button
          type="button"
          size="lg"
          disabled={saving}
          onClick={() => void handleSave(true)}
        >
          <CheckCircle2 className="h-4 w-4" />
          {saving ? "Calculating..." : "Save & View Feasibility Dashboard"}
        </Button>
      </div>
    </div>
  );
}

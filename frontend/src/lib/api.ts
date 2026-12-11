import type {
  AdaptiveQuestion,
  ClassificationOption,
  ClassificationSuggestion,
  EvaluationBundle,
  QuestionAnswerValue,
  QuestionnaireSummary,
  StartupListItem,
} from "@/types/ventureboard";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "/api/v1";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers ?? {}),
    },
    cache: "no-store",
  });

  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const errBody = await res.json();
      if (typeof errBody?.detail === "string") {
        detail = errBody.detail;
      } else if (Array.isArray(errBody?.detail)) {
        detail = errBody.detail
          .map((d: { message?: string; msg?: string }) => d.message || d.msg || JSON.stringify(d))
          .join("; ");
      }
    } catch {
      // ignore non-JSON error bodies
    }
    throw new Error(detail);
  }

  if (res.status === 204) {
    return undefined as T;
  }
  return res.json() as Promise<T>;
}

export const ventureApi = {
  health: () => request<{ status: string; service: string; default_currency: string }>("/health"),

  getClassificationMetadata: () =>
    request<{
      business_types: ClassificationOption[];
      business_models: ClassificationOption[];
    }>("/metadata/classifications"),

  suggestClassification: (payload: {
    business_idea: string;
    target_customer_segment: string;
    offering_type: string;
  }) =>
    request<ClassificationSuggestion>("/metadata/suggest-classification", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  listStartups: () => request<{ items: StartupListItem[]; count: number }>("/startups"),

  createStartup: (payload: {
    startup_name: string;
    business_idea: string;
    industry: string;
    country: string;
    state_region: string;
    target_city_market: string;
    offering_type: "Product" | "Service" | "Hybrid";
    target_customer_segment: string;
    business_type: "B2B" | "B2C" | "B2B2C" | "C2C";
    business_model: string;
    available_capital_inr: number | null;
    launch_timeline: string;
  }) =>
    request<EvaluationBundle>("/startups", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  createIsolatedDemo: () =>
    request<EvaluationBundle>("/startups/demo-inr", {
      method: "POST",
    }),

  getEvaluation: (startupId: string) => request<EvaluationBundle>(`/startups/${startupId}`),

  deleteStartup: (startupId: string) =>
    request<void>(`/startups/${startupId}`, { method: "DELETE" }),

  getQuestionnaire: (startupId: string) =>
    request<{
      startup_id: string;
      startup_name: string;
      business_type: string;
      business_model: string;
      questions: AdaptiveQuestion[];
      answers: Record<string, QuestionAnswerValue>;
      summary: QuestionnaireSummary;
    }>(`/startups/${startupId}/questionnaire`),

  saveQuestionnaire: (
    startupId: string,
    answers: Record<string, QuestionAnswerValue>,
    markCompleted: boolean
  ) =>
    request<EvaluationBundle & { questions: AdaptiveQuestion[] }>(
      `/startups/${startupId}/questionnaire`,
      {
        method: "PUT",
        body: JSON.stringify({ answers, mark_completed: markCompleted }),
      }
    ),

  recalculateFinancials: (
    startupId: string,
    overrides: Record<string, number | null>,
    growthRateMonthlyPct = 4.0
  ) =>
    request<EvaluationBundle>(`/startups/${startupId}/recalculate`, {
      method: "POST",
      body: JSON.stringify({
        overrides,
        growth_rate_monthly_pct: growthRateMonthlyPct,
      }),
    }),

  simulateScenarios: (
    startupId: string,
    params: {
      selling_price_multiplier: number;
      volume_multiplier: number;
      marketing_budget_multiplier: number;
      fixed_cost_multiplier: number;
      variable_cost_multiplier: number;
      churn_delta_pct: number;
      growth_rate_monthly_pct: number;
      available_capital_inr?: number | null;
    }
  ) =>
    request<{
      startup_id: string;
      startup_name: string;
      currency: string;
      scenarios: Record<
        "base" | "optimistic" | "pessimistic" | "custom",
        {
          summary: EvaluationBundle["financials"]["summary"];
          quarterly_cash_flow: EvaluationBundle["financials"]["quarterly_cash_flow"];
        }
      >;
    }>(`/startups/${startupId}/simulate`, {
      method: "POST",
      body: JSON.stringify(params),
    }),

  getScoringSettings: () =>
    request<{ weights: Record<string, number>; display_currency: "INR" | "USD" }>(
      "/settings/scoring"
    ),

  updateScoringSettings: (weights: Record<string, number>, displayCurrency: "INR" | "USD") =>
    request<{ weights: Record<string, number>; display_currency: "INR" | "USD" }>(
      "/settings/scoring",
      {
        method: "PUT",
        body: JSON.stringify({ weights, display_currency: displayCurrency }),
      }
    ),
};

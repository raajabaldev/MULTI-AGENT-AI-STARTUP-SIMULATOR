export type DataProvenance =
  | "user_input"
  | "calculated"
  | "estimated"
  | "user_override"
  | "external_source"
  | "demo_data";

export interface ClassificationOption {
  value: string;
  label: string;
  description: string;
}

export interface ClassificationSuggestion {
  suggested_business_type: "B2B" | "B2C" | "B2B2C" | "C2C";
  business_type_reason: string;
  suggested_business_model: string;
  business_model_reason: string;
}

export interface QuestionAnswerValue {
  value: string | number | boolean | null;
  is_unknown: boolean;
  note?: string | null;
}

export interface AdaptiveQuestion {
  id: string;
  section: string;
  label: string;
  input_type: "currency_inr" | "number" | "percentage" | "boolean" | "select";
  unit: string;
  explanation: string;
  required_for_core_math: boolean;
  allow_unknown: boolean;
  min_value: number | null;
  max_value: number | null;
  options: string[] | null;
  depends_on: { question_id: string; equals: unknown } | null;
  placeholder: string;
}

export interface QuestionnaireSummary {
  total_questions: number;
  answered_count: number;
  unknown_count: number;
  missing_required_count: number;
  completion_pct: number;
  core_math_coverage_pct: number;
  missing_required: { id: string; label: string; unit: string }[];
  unknown_fields: { id: string; label: string; unit: string }[];
  validation_errors: { id: string; message: string }[];
  warnings: string[];
  sufficient_for_full_assessment: boolean;
}

export interface StartupRecord {
  id: string;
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
  questionnaire_answers: Record<string, QuestionAnswerValue>;
  questionnaire_completed: boolean;
  is_demo: boolean;
  created_at: string;
  updated_at: string;
}

export interface StartupListItem extends StartupRecord {
  summary: {
    overall_score: number | null;
    overall_status: string;
    confidence_level: string;
    annual_revenue_inr: number | null;
    recommended_capital_inr: number | null;
    completion_pct: number;
  };
}

export interface EconomicMetricItem {
  key: string;
  name: string;
  category: "production" | "cost" | "market";
  status: "calculated" | "insufficient_data" | "not_applicable";
  input_variables: Record<string, unknown>;
  formula: string;
  result: number | string | null;
  unit: string;
  explanation: string;
  assumptions: string[];
  missing_inputs: string[];
}

export interface EconomicsAnalysis {
  unit_label: string;
  production_relevant: boolean;
  metrics: EconomicMetricItem[];
  summary: {
    fixed_cost_monthly_inr: number | null;
    variable_cost_per_unit_inr: number | null;
    average_cost_per_unit_inr: number | null;
    marginal_cost_per_unit_inr: number | null;
    contribution_margin_inr: number | null;
    contribution_margin_ratio_pct: number | null;
    break_even_quantity: number | null;
    break_even_revenue_inr: number | null;
    equilibrium_price_inr: number | null;
    equilibrium_quantity: number | null;
    price_elasticity: number | null;
  };
  charts: {
    production_schedule: { labour_units: number; tp: number; ap: number; mp: number }[];
    cost_curve: {
      quantity: number;
      fc: number;
      vc: number;
      tc: number;
      afc: number;
      avc: number;
      sac: number;
      lac: number;
      mc: number;
    }[];
    break_even_curve: {
      units: number;
      revenue: number;
      total_cost: number;
      fixed_cost: number;
    }[];
    demand_supply_curve: {
      price: number;
      quantity_demanded: number;
      quantity_supplied: number;
      projected_revenue: number;
    }[];
  };
}

export interface FinancialMetricItem {
  key: string;
  label: string;
  value: number | string | null;
  unit: string;
  formula: string;
  explanation: string;
  provenance: DataProvenance;
  status: "calculated" | "insufficient_data" | "not_applicable";
  missing_inputs: string[];
}

export interface FinancialSummary {
  available_capital_inr: number | null;
  initial_investment_inr: number | null;
  recommended_capital_inr: number | null;
  capital_gap_inr: number | null;
  monthly_revenue_inr: number | null;
  annual_revenue_inr: number | null;
  monthly_fixed_cost_inr: number | null;
  monthly_variable_cost_inr: number | null;
  monthly_total_expenses_inr: number | null;
  gross_margin_pct: number | null;
  net_profit_monthly_inr: number | null;
  net_profit_annual_inr: number | null;
  net_margin_pct: number | null;
  break_even_units_monthly: number | null;
  break_even_revenue_monthly_inr: number | null;
  break_even_month: number | null;
  burn_rate_monthly_inr: number | null;
  cash_runway_months: number | string | null;
  cac_inr: number | null;
  ltv_inr: number | null;
  ltv_cac_ratio: number | null;
  roi_pct: number | null;
  npv_inr: number | null;
  irr_pct: number | null;
  mrr_inr: number | null;
  arr_inr: number | null;
}

export interface FinancialAnalysis {
  currency: string;
  locale: string;
  metrics: FinancialMetricItem[];
  summary: FinancialSummary;
  cash_flow_monthly: {
    month: number;
    label: string;
    revenue: number;
    expenses: number;
    net_cash_flow: number;
    cumulative_profit: number;
    cash_balance: number;
  }[];
  quarterly_cash_flow: {
    period: string;
    revenue: number;
    expenses: number;
    net_cash_flow: number;
  }[];
  cost_distribution: {
    category: string;
    monthly_amount: number;
    annual_amount: number;
    percentage: number;
    color: string;
  }[];
  assumptions_register: {
    variable: string;
    label: string;
    value: string | number;
    source: string;
    note: string;
  }[];
  missing_inputs: string[];
  unknown_inputs: string[];
}

export interface FeasibilityPillar {
  key: string;
  name: string;
  weight_pct: number;
  score: number | null;
  status: string;
  explanation: string;
  positive_factors: string[];
  negative_factors: string[];
  missing_inputs: string[];
}

export interface FeasibilityAssessment {
  overall_score: number | null;
  overall_status: string;
  verdict: string;
  confidence_level: string;
  evidence_quality_pct: number;
  evaluated_pillars_count: number;
  total_pillars_count: number;
  pillars: FeasibilityPillar[];
  positive_factors: string[];
  negative_factors: string[];
  missing_information: string[];
  warnings: string[];
  recommended_actions: string[];
  entrepreneur_responsibilities: string[];
}

export interface EvaluationBundle {
  startup: StartupRecord;
  questionnaire_summary: QuestionnaireSummary;
  economics: EconomicsAnalysis;
  financials: FinancialAnalysis;
  feasibility: FeasibilityAssessment;
  scoring_weights: Record<string, number>;
  display_currency: "INR" | "USD";
}

export type DataProvenance =
  | "user_input"
  | "calculated"
  | "estimated"
  | "user_override"
  | "external_source"
  | "demo_data";

export type EvidenceStatus =
  | "USER-PROVIDED"
  | "EXTERNALLY VERIFIED"
  | "RESEARCHED ESTIMATE"
  | "AI-ESTIMATED"
  | "CALCULATED"
  | "UNKNOWN"
  | "RESEARCH_REQUESTED";

export interface ClassificationOption {
  value: string;
  label: string;
  description: string;
}

export interface ClassificationMetadata {
  customer_relationships: ClassificationOption[];
  operating_models: string[];
  revenue_models: string[];
  distribution_channels: string[];
  sourcing_fulfilment_models: string[];
  startup_stages: ClassificationOption[];
}

export interface BusinessClassification {
  customer_relationships: string[];
  operating_models: string[];
  revenue_models: string[];
  distribution_channels: string[];
  sourcing_fulfilment_models: string[];
  primary_engine_model: string;
  confirmed_by_user: boolean;
  classification_source: string;
  notes: string[];
}

export interface IdeaClassificationResult extends BusinessClassification {
  industry: string;
  offering_type: string;
  target_market: string;
  possible_customer_segments: string[];
  problem_summary: string;
  value_proposition: string;
  extracted_budget_inr: number | null;
}

export interface QuestionAnswerValue {
  value: string | number | boolean | null;
  answer_text?: string | null;
  is_unknown: boolean;
  research_requested?: boolean;
  status?: EvidenceStatus;
  note?: string | null;
}

export interface AdaptiveQuestion {
  id: string;
  section: string;
  label: string;
  why_it_matters: string;
  input_type: "currency_inr" | "number" | "percentage" | "boolean" | "select" | "text";
  unit: string;
  explanation: string;
  priority_rank: number;
  quick_mode_include: boolean;
  required_for_core_math: boolean;
  allow_unknown: boolean;
  allow_research: boolean;
  allow_natural_language: boolean;
  min_value: number | null;
  max_value: number | null;
  options: string[] | null;
  suggested_answers: string[] | null;
  depends_on: { question_id: string; equals: unknown } | null;
  placeholder: string;
}

export interface QuestionnaireSummary {
  assessment_mode: "quick" | "detailed";
  startup_stage: string;
  total_questions: number;
  answered_count: number;
  estimated_count: number;
  unknown_count: number;
  research_requested_count: number;
  missing_required_count: number;
  completion_pct: number;
  information_completeness_pct: number;
  evidence_quality_pct: number;
  research_coverage_pct: number;
  core_math_coverage_pct: number;
  missing_required: { id: string; label: string; unit: string }[];
  unknown_fields: { id: string; label: string; unit: string }[];
  research_requested_fields: { id: string; label: string; unit: string }[];
  estimated_fields: { id: string; label: string; unit: string }[];
  validation_errors: { id: string; message: string }[];
  warnings: string[];
  sufficient_for_preliminary_evaluation: boolean;
}

export interface StartupRecord {
  id: string;
  startup_name: string;
  business_idea: string;
  problem_statement: string;
  industry: string;
  country: string;
  state_region: string;
  target_city_market: string;
  offering_type: string;
  target_customer_segment: string;
  business_type: string;
  business_model: string;
  startup_stage: string;
  assessment_mode: "quick" | "detailed";
  budget_status: string;
  available_capital_inr: number | null;
  launch_timeline: string;
  questionnaire_answers: Record<string, QuestionAnswerValue>;
  questionnaire_completed: boolean;
  current_version: number;
  is_demo: boolean;
  created_at: string;
  updated_at: string;
}

export interface StartupListItem extends StartupRecord {
  classification: BusinessClassification;
  summary: {
    overall_score: number | null;
    overall_status: string;
    confidence_level: string;
    annual_revenue_inr: number | null;
    recommended_capital_inr: number | null;
    completion_pct: number;
    information_completeness_pct: number;
    evidence_quality_pct: number;
    research_coverage_pct: number;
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

export interface EvidenceLedgerEntry {
  variable_key: string;
  label: string;
  value_display: string;
  numeric_value: number | null;
  unit: string;
  info_status: EvidenceStatus;
  method: string;
  source_name: string;
  key_assumptions: string;
  confidence: string;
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
  evidence_ledger: EvidenceLedgerEntry[];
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
  classification: BusinessClassification;
  profile: {
    problem_summary: string;
    value_proposition: string;
    possible_customer_segments: string[];
    extracted_hints: Record<string, unknown>;
  };
  questionnaire_summary: QuestionnaireSummary;
  economics: EconomicsAnalysis;
  financials: FinancialAnalysis;
  feasibility: FeasibilityAssessment;
  scoring_weights: Record<string, number>;
  display_currency: "INR" | "USD";
  versions: {
    version_number: number;
    note: string;
    snapshot_summary: Record<string, unknown>;
    created_at: string;
  }[];
}

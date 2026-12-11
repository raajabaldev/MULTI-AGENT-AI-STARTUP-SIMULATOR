"""Pydantic schemas for 5-D classification, Business Discovery intake, questionnaire, and simulation."""

from __future__ import annotations

from datetime import datetime
from typing import Any
from pydantic import BaseModel, Field


class IdeaClassifyRequest(BaseModel):
    business_idea: str = Field(..., min_length=5)
    problem_statement: str = ""
    intended_customers: str = ""
    target_geography: str = ""


class ClassificationPayload(BaseModel):
    customer_relationships: list[str] = Field(..., min_length=1)
    operating_models: list[str] = Field(..., min_length=1)
    revenue_models: list[str] = Field(..., min_length=1)
    distribution_channels: list[str] = Field(default_factory=lambda: ["Undecided"])
    sourcing_fulfilment_models: list[str] = Field(default_factory=lambda: ["Undecided"])
    primary_engine_model: str | None = None
    confirmed_by_user: bool = True


class StartupCreate(BaseModel):
    startup_name: str = Field(default="", max_length=160)
    business_idea: str = Field(..., min_length=5)
    problem_statement: str = ""
    intended_customers: str = ""
    target_city_market: str = Field(default="Pan-India", min_length=2, max_length=120)
    state_region: str = Field(default="India", max_length=120)
    country: str = Field(default="India", max_length=80)
    startup_stage: str = Field(default="Idea Stage")
    assessment_mode: str = Field(default="quick", pattern="^(quick|detailed)$")
    budget_status: str = Field(default="not_sure", pattern="^(known|not_sure)$")
    available_capital_inr: float | None = Field(default=None, ge=0)
    launch_timeline: str = Field(default="3-6 months", max_length=80)

    # Optional pre-confirmed classification & metadata (auto-classified if omitted)
    industry: str | None = None
    offering_type: str | None = None
    classification: ClassificationPayload | None = None


class StartupUpdate(BaseModel):
    startup_name: str | None = None
    business_idea: str | None = None
    problem_statement: str | None = None
    industry: str | None = None
    country: str | None = None
    state_region: str | None = None
    target_city_market: str | None = None
    offering_type: str | None = None
    target_customer_segment: str | None = None
    startup_stage: str | None = None
    assessment_mode: str | None = Field(default=None, pattern="^(quick|detailed)$")
    budget_status: str | None = None
    available_capital_inr: float | None = Field(default=None, ge=0)
    launch_timeline: str | None = None


class QuestionnaireAnswerValue(BaseModel):
    value: Any = None
    answer_text: str | None = None
    is_unknown: bool = False
    research_requested: bool = False
    status: str | None = None  # USER-PROVIDED | UNKNOWN | RESEARCH_REQUESTED | AI-ESTIMATED
    note: str | None = None


class QuestionnaireSaveRequest(BaseModel):
    answers: dict[str, QuestionnaireAnswerValue]
    mark_completed: bool = False
    assessment_mode: str | None = Field(default=None, pattern="^(quick|detailed)$")
    version_note: str | None = None


class ResearchQuestionRequest(BaseModel):
    question_id: str | None = None  # If None, populates preliminary AI-ESTIMATED benchmarks for unanswered quick items


class FinancialOverridesRequest(BaseModel):
    overrides: dict[str, float | None] = Field(default_factory=dict)
    growth_rate_monthly_pct: float = Field(default=4.0, ge=-50.0, le=100.0)


class ScenarioSimulateRequest(BaseModel):
    selling_price_multiplier: float = Field(default=1.0, gt=0.1, le=5.0)
    volume_multiplier: float = Field(default=1.0, gt=0.1, le=5.0)
    marketing_budget_multiplier: float = Field(default=1.0, ge=0.0, le=5.0)
    fixed_cost_multiplier: float = Field(default=1.0, gt=0.1, le=5.0)
    variable_cost_multiplier: float = Field(default=1.0, gt=0.1, le=5.0)
    churn_delta_pct: float = Field(default=0.0, ge=-50.0, le=50.0)
    growth_rate_monthly_pct: float = Field(default=4.0, ge=-20.0, le=50.0)
    available_capital_inr: float | None = Field(default=None, ge=0)


class ScoringConfigUpdate(BaseModel):
    weights: dict[str, float]
    display_currency: str = Field(default="INR", pattern="^(INR|USD)$")


class StartupOut(BaseModel):
    id: str
    startup_name: str
    business_idea: str
    problem_statement: str
    industry: str
    country: str
    state_region: str
    target_city_market: str
    offering_type: str
    target_customer_segment: str
    business_type: str
    business_model: str
    startup_stage: str
    assessment_mode: str
    budget_status: str
    available_capital_inr: float | None
    launch_timeline: str
    questionnaire_answers: dict[str, Any]
    questionnaire_completed: bool
    current_version: int
    is_demo: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}

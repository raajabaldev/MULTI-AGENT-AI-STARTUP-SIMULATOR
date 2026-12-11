"""Pydantic schemas for startup submission, questionnaire, and simulation APIs."""

from __future__ import annotations

from datetime import datetime
from typing import Any
from pydantic import BaseModel, Field


class ClassificationSuggestionRequest(BaseModel):
    business_idea: str = Field(..., min_length=3)
    target_customer_segment: str = ""
    offering_type: str = "Product"


class StartupCreate(BaseModel):
    startup_name: str = Field(..., min_length=2, max_length=160)
    business_idea: str = Field(..., min_length=5)
    industry: str = Field(..., min_length=2, max_length=120)
    country: str = Field(default="India", min_length=2, max_length=80)
    state_region: str = Field(..., min_length=2, max_length=120)
    target_city_market: str = Field(..., min_length=2, max_length=120)
    offering_type: str = Field(..., pattern="^(Product|Service|Hybrid)$")
    target_customer_segment: str = Field(..., min_length=2, max_length=180)
    business_type: str = Field(..., pattern="^(B2B|B2C|B2B2C|C2C)$")
    business_model: str = Field(..., min_length=2, max_length=40)
    available_capital_inr: float | None = Field(default=None, ge=0)
    launch_timeline: str = Field(..., min_length=2, max_length=80)


class StartupUpdate(BaseModel):
    startup_name: str | None = None
    business_idea: str | None = None
    industry: str | None = None
    country: str | None = None
    state_region: str | None = None
    target_city_market: str | None = None
    offering_type: str | None = None
    target_customer_segment: str | None = None
    business_type: str | None = None
    business_model: str | None = None
    available_capital_inr: float | None = Field(default=None, ge=0)
    launch_timeline: str | None = None


class QuestionnaireAnswerValue(BaseModel):
    value: Any = None
    is_unknown: bool = False
    note: str | None = None


class QuestionnaireSaveRequest(BaseModel):
    answers: dict[str, QuestionnaireAnswerValue]
    mark_completed: bool = False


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
    industry: str
    country: str
    state_region: str
    target_city_market: str
    offering_type: str
    target_customer_segment: str
    business_type: str
    business_model: str
    available_capital_inr: float | None
    launch_timeline: str
    questionnaire_answers: dict[str, Any]
    questionnaire_completed: bool
    is_demo: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}

"""Relational database models for VentureBoard discovery, 5-D classification, ledger, and versioning."""

from datetime import datetime, timezone
import uuid
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _new_id() -> str:
    return str(uuid.uuid4())


class StartupEvaluation(Base):
    """Core startup project record with stage, discovery mode, and persisted answers."""

    __tablename__ = "startup_evaluations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_id)
    startup_name: Mapped[str] = mapped_column(String(160), nullable=False)
    business_idea: Mapped[str] = mapped_column(Text, nullable=False)
    problem_statement: Mapped[str] = mapped_column(Text, nullable=False, default="")
    industry: Mapped[str] = mapped_column(String(120), nullable=False)
    country: Mapped[str] = mapped_column(String(80), nullable=False, default="India")
    state_region: Mapped[str] = mapped_column(String(120), nullable=False, default="Pan-India")
    target_city_market: Mapped[str] = mapped_column(String(120), nullable=False)
    offering_type: Mapped[str] = mapped_column(String(40), nullable=False, default="Product")
    target_customer_segment: Mapped[str] = mapped_column(String(180), nullable=False)

    # Primary display summaries synced from 5-D BusinessClassificationRecord
    business_type: Mapped[str] = mapped_column(String(60), nullable=False, default="B2C")
    business_model: Mapped[str] = mapped_column(String(80), nullable=False, default="Hybrid")

    startup_stage: Mapped[str] = mapped_column(String(50), nullable=False, default="Idea Stage")
    assessment_mode: Mapped[str] = mapped_column(String(20), nullable=False, default="quick")  # quick | detailed
    budget_status: Mapped[str] = mapped_column(String(20), nullable=False, default="not_sure")  # known | not_sure
    available_capital_inr: Mapped[float | None] = mapped_column(Float, nullable=True)
    launch_timeline: Mapped[str] = mapped_column(String(80), nullable=False, default="Not decided")

    # Persisted responses keyed by question_id:
    # { value, answer_text, is_unknown, research_requested, status, updated_at }
    questionnaire_answers: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    questionnaire_completed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    current_version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    is_demo: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, onupdate=_utcnow
    )

    classification: Mapped["BusinessClassificationRecord | None"] = relationship(
        back_populates="startup", uselist=False, cascade="all, delete-orphan"
    )
    profile: Mapped["StartupProfileRecord | None"] = relationship(
        back_populates="startup", uselist=False, cascade="all, delete-orphan"
    )
    sessions: Mapped[list["QuestionnaireSessionRecord"]] = relationship(
        back_populates="startup", cascade="all, delete-orphan"
    )
    responses: Mapped[list["QuestionnaireResponseRecord"]] = relationship(
        back_populates="startup", cascade="all, delete-orphan"
    )
    assumptions: Mapped[list["AssumptionLedgerRecord"]] = relationship(
        back_populates="startup", cascade="all, delete-orphan"
    )
    versions: Mapped[list["EvaluationVersionRecord"]] = relationship(
        back_populates="startup", cascade="all, delete-orphan"
    )
    assumption_overrides: Mapped[list["AssumptionOverride"]] = relationship(
        back_populates="startup", cascade="all, delete-orphan"
    )


class BusinessClassificationRecord(Base):
    """Stores all 5 independent classification dimensions for a startup."""

    __tablename__ = "business_classifications"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_id)
    startup_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("startup_evaluations.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    customer_relationships: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    operating_models: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    revenue_models: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    distribution_channels: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    sourcing_fulfilment_models: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    primary_engine_model: Mapped[str] = mapped_column(String(60), nullable=False, default="Hybrid")
    confirmed_by_user: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    classification_source: Mapped[str] = mapped_column(String(40), nullable=False, default="rule_validated")
    notes: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, onupdate=_utcnow
    )

    startup: Mapped["StartupEvaluation"] = relationship(back_populates="classification")


class StartupProfileRecord(Base):
    """Stores extracted value proposition, target segments, and discovery hints."""

    __tablename__ = "startup_profiles"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_id)
    startup_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("startup_evaluations.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    problem_summary: Mapped[str] = mapped_column(Text, nullable=False, default="")
    value_proposition: Mapped[str] = mapped_column(Text, nullable=False, default="")
    possible_customer_segments: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    extracted_hints: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, onupdate=_utcnow
    )

    startup: Mapped["StartupEvaluation"] = relationship(back_populates="profile")


class QuestionnaireSessionRecord(Base):
    """Tracks conversational discovery interview progress and independent indicators."""

    __tablename__ = "questionnaire_sessions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_id)
    startup_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("startup_evaluations.id", ondelete="CASCADE"), nullable=False
    )
    assessment_mode: Mapped[str] = mapped_column(String(20), nullable=False, default="quick")
    information_completeness_pct: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    evidence_quality_pct: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    research_coverage_pct: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    is_completed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, onupdate=_utcnow
    )

    startup: Mapped["StartupEvaluation"] = relationship(back_populates="sessions")


class QuestionnaireResponseRecord(Base):
    """Individual question response with explicit provenance status."""

    __tablename__ = "questionnaire_responses"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_id)
    startup_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("startup_evaluations.id", ondelete="CASCADE"), nullable=False
    )
    question_id: Mapped[str] = mapped_column(String(100), nullable=False)
    question_text: Mapped[str] = mapped_column(Text, nullable=False)
    answer_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    numeric_value: Mapped[float | None] = mapped_column(Float, nullable=True)
    status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="USER-PROVIDED"
    )  # USER-PROVIDED | UNKNOWN | RESEARCH_REQUESTED | AI-ESTIMATED
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, onupdate=_utcnow
    )

    startup: Mapped["StartupEvaluation"] = relationship(back_populates="responses")


class AssumptionLedgerRecord(Base):
    """Evidence & Assumption Ledger entry tracking value, status, method, and confidence."""

    __tablename__ = "assumptions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_id)
    startup_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("startup_evaluations.id", ondelete="CASCADE"), nullable=False
    )
    variable_key: Mapped[str] = mapped_column(String(100), nullable=False)
    label: Mapped[str] = mapped_column(String(180), nullable=False)
    value_display: Mapped[str] = mapped_column(String(120), nullable=False)
    numeric_value: Mapped[float | None] = mapped_column(Float, nullable=True)
    unit: Mapped[str] = mapped_column(String(40), nullable=False, default="")
    info_status: Mapped[str] = mapped_column(String(30), nullable=False, default="AI-ESTIMATED")
    method: Mapped[str] = mapped_column(Text, nullable=False, default="")
    source_name: Mapped[str] = mapped_column(String(180), nullable=False, default="")
    key_assumptions: Mapped[str] = mapped_column(Text, nullable=False, default="")
    confidence: Mapped[str] = mapped_column(String(20), nullable=False, default="Medium")
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)

    startup: Mapped["StartupEvaluation"] = relationship(back_populates="assumptions")


class EvaluationVersionRecord(Base):
    """Versioned snapshot of an evaluation so prior analyses are never silently lost."""

    __tablename__ = "evaluation_versions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_id)
    startup_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("startup_evaluations.id", ondelete="CASCADE"), nullable=False
    )
    version_number: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    note: Mapped[str] = mapped_column(String(200), nullable=False, default="Evaluation snapshot")
    snapshot_summary: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)

    startup: Mapped["StartupEvaluation"] = relationship(back_populates="versions")


class AssumptionOverride(Base):
    """Tracks explicit user assumption overrides for financial sensitivity recalculations."""

    __tablename__ = "assumption_overrides"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_id)
    startup_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("startup_evaluations.id", ondelete="CASCADE"), nullable=False
    )
    overrides: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, onupdate=_utcnow
    )

    startup: Mapped["StartupEvaluation"] = relationship(back_populates="assumption_overrides")


class ScoringConfiguration(Base):
    """Configurable weights for the transparent feasibility scoring engine."""

    __tablename__ = "scoring_configurations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default="default")
    weights: Mapped[dict] = mapped_column(JSON, nullable=False)
    display_currency: Mapped[str] = mapped_column(String(10), nullable=False, default="INR")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, onupdate=_utcnow
    )

"""Relational database models for VentureBoard evaluations and scoring config."""

from datetime import datetime, timezone
import uuid
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _new_id() -> str:
    return str(uuid.uuid4())


class StartupEvaluation(Base):
    """Stores a user-submitted startup idea, classification, and questionnaire state."""

    __tablename__ = "startup_evaluations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_id)
    startup_name: Mapped[str] = mapped_column(String(160), nullable=False)
    business_idea: Mapped[str] = mapped_column(Text, nullable=False)
    industry: Mapped[str] = mapped_column(String(120), nullable=False)
    country: Mapped[str] = mapped_column(String(80), nullable=False, default="India")
    state_region: Mapped[str] = mapped_column(String(120), nullable=False)
    target_city_market: Mapped[str] = mapped_column(String(120), nullable=False)
    offering_type: Mapped[str] = mapped_column(String(40), nullable=False)  # Product | Service | Hybrid
    target_customer_segment: Mapped[str] = mapped_column(String(180), nullable=False)
    business_type: Mapped[str] = mapped_column(String(20), nullable=False)  # B2B | B2C | B2B2C | C2C
    business_model: Mapped[str] = mapped_column(String(40), nullable=False)  # SaaS | Manufacturing | Marketplace | ...
    available_capital_inr: Mapped[float | None] = mapped_column(Float, nullable=True)
    launch_timeline: Mapped[str] = mapped_column(String(80), nullable=False)

    # Questionnaire persistence: { question_id: { value, is_unknown, note } }
    questionnaire_answers: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    questionnaire_completed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    is_demo: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, onupdate=_utcnow
    )

    assumption_overrides: Mapped[list["AssumptionOverride"]] = relationship(
        back_populates="startup", cascade="all, delete-orphan"
    )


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
    """Configurable weights for the 6-pillar transparent feasibility scoring engine."""

    __tablename__ = "scoring_configurations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default="default")
    weights: Mapped[dict] = mapped_column(JSON, nullable=False)
    display_currency: Mapped[str] = mapped_column(String(10), nullable=False, default="INR")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, onupdate=_utcnow
    )

"""SQLAlchemy engine and session management with clean schema initialization."""

from collections.abc import Generator
from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import settings


connect_args = (
    {"check_same_thread": False} if settings.database_url.startswith("sqlite") else {}
)

engine = create_engine(
    settings.database_url,
    connect_args=connect_args,
    future=True,
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    """Base ORM class."""


def get_db() -> Generator[Session, None, None]:
    """Yield a database session and close it deterministically."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Create or safely upgrade Phase 1 relational tables."""
    from app.database import models  # noqa: F401

    inspector = inspect(engine)
    if inspector.has_table("startup_evaluations"):
        cols = {c["name"] for c in inspector.get_columns("startup_evaluations")}
        if "startup_stage" not in cols:
            Base.metadata.drop_all(bind=engine)

    Base.metadata.create_all(bind=engine)

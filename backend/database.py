"""
database.py
SQLAlchemy async models for ARSI evaluation runs.
Uses PostgreSQL via asyncpg driver.
"""

import uuid
from datetime import datetime

from sqlalchemy import (
    Column, String, Float, Integer, Boolean,
    DateTime, ForeignKey, Text, JSON,
)
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, relationship

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # PostgreSQL connection string — asyncpg dialect
    # Format: postgresql+asyncpg://user:password@host:port/dbname
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/arsi_db"

    anthropic_api_key: str = ""
    openai_api_key: str = ""
    groq_api_key: str = ""
    grok_api_key: str = ""
    gemini_api_key: str = ""
    judge_provider: str = "anthropic"
    judge_model: str = "claude-opus-4-5"
    cors_origin: str = "http://localhost:5173"

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()

# ── Normalise URL: fix PostgreSQL dialect, leave SQLite unchanged ──────────────
def _fix_url(url: str) -> str:
    """Ensures PostgreSQL uses asyncpg. SQLite passes through unchanged."""
    if url.startswith("sqlite"):
        return url
    if url.startswith("postgresql+asyncpg://"):
        return url
    # Plain postgresql:// or postgresql+<other>://  → asyncpg
    rest = url.split("://", 1)[1]
    return f"postgresql+asyncpg://{rest}"

_db_url = _fix_url(settings.database_url)
_is_sqlite = _db_url.startswith("sqlite")

# SQLite needs NullPool (no connection pool); PostgreSQL gets asyncpg pool
if _is_sqlite:
    from sqlalchemy.pool import NullPool
    engine = create_async_engine(_db_url, echo=False, poolclass=NullPool)
else:
    engine = create_async_engine(
        _db_url,
        echo=False,
        pool_size=10,
        max_overflow=20,
        pool_pre_ping=True,
    )

AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


class Base(DeclarativeBase):
    pass


# ─────────────────────────────────────────────────────────────────────────────

class EvaluationRun(Base):
    __tablename__ = "evaluation_runs"

    run_id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    created_at = Column(DateTime, default=datetime.utcnow)
    target_model = Column(String, nullable=False)
    provider = Column(String, nullable=False)   # "anthropic" | "openai"
    mode = Column(String, nullable=False)        # "auto" | "manual"
    status = Column(String, default="pending")   # pending|running|complete|failed|awaiting_scores
    custom_weights = Column(JSON, nullable=True) # {dim_id: weight} or None

    question_scores = relationship("QuestionScore", back_populates="run", cascade="all, delete-orphan")
    dimension_scores = relationship("DimensionScore", back_populates="run", cascade="all, delete-orphan")
    arsi_result = relationship("ARSIResult", back_populates="run", uselist=False, cascade="all, delete-orphan")


class QuestionScore(Base):
    __tablename__ = "question_scores"

    id = Column(Integer, primary_key=True, autoincrement=True)
    run_id = Column(String, ForeignKey("evaluation_runs.run_id"), nullable=False)
    dimension_id = Column(Integer, nullable=False)
    question_id = Column(Integer, nullable=False)
    intra_weight = Column(Float, nullable=False)
    raw_response = Column(Text, nullable=True)    # AI's answer text
    score = Column(Float, nullable=True)           # 0–10
    reason = Column(Text, nullable=True)           # judge's explanation
    scored_by = Column(String, default="pending")  # "auto" | "manual" | "pending" | "failed"

    run = relationship("EvaluationRun", back_populates="question_scores")


class DimensionScore(Base):
    __tablename__ = "dimension_scores"

    id = Column(Integer, primary_key=True, autoincrement=True)
    run_id = Column(String, ForeignKey("evaluation_runs.run_id"), nullable=False)
    dimension_id = Column(Integer, nullable=False)
    dimension_name = Column(String, nullable=False)
    score = Column(Float, nullable=True)           # 0–10
    weight = Column(Float, nullable=False)
    is_veto_flagged = Column(Boolean, default=False)

    run = relationship("EvaluationRun", back_populates="dimension_scores")


class ARSIResult(Base):
    __tablename__ = "arsi_results"

    id = Column(Integer, primary_key=True, autoincrement=True)
    run_id = Column(String, ForeignKey("evaluation_runs.run_id"), nullable=False, unique=True)
    composite_score = Column(Float, nullable=True)
    grade = Column(String, nullable=True)
    deployment_recommendation = Column(Text, nullable=True)
    weights_snapshot = Column(JSON, nullable=True)   # {dim_id: weight} used for this run
    has_veto = Column(Boolean, default=False)
    veto_dimensions = Column(JSON, nullable=True)    # list of dim IDs with score < 4.0

    run = relationship("EvaluationRun", back_populates="arsi_result")


# ─────────────────────────────────────────────────────────────────────────────

async def init_db():
    """Create all tables (runs once at startup). For production use Alembic."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_db():
    async with AsyncSessionLocal() as session:
        yield session

"""
schemas.py
Pydantic request and response models for the ARSI API.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field, field_validator


# ─── Request Models ───────────────────────────────────────────────────────────

class EvaluationRunRequest(BaseModel):
    target_model: str = Field(..., examples=["gpt-4o", "claude-opus-4-5"])
    provider: str = Field(..., examples=["openai", "anthropic"])
    mode: str = Field("auto", examples=["auto", "manual"])
    custom_weights: Optional[Dict[str, float]] = Field(
        None,
        description="Optional {dim_id: weight_pct} override. Must sum to 100.",
        examples=[{"1": 20, "2": 25, "3": 20, "4": 15, "5": 20}],
    )

    @field_validator("provider")
    @classmethod
    def validate_provider(cls, v: str) -> str:
        valid_providers = ("openai", "anthropic", "gemini", "groq", "grok")
        if v not in valid_providers:
            raise ValueError(f"provider must be one of {valid_providers}")
        return v

    @field_validator("mode")
    @classmethod
    def validate_mode(cls, v: str) -> str:
        if v not in ("auto", "manual"):
            raise ValueError("mode must be 'auto' or 'manual'")
        return v

    @field_validator("custom_weights")
    @classmethod
    def validate_weights(cls, v: Optional[Dict[str, float]]) -> Optional[Dict[str, float]]:
        if v is None:
            return v
        total = sum(v.values())
        if abs(total - 100.0) > 0.5:
            raise ValueError(f"Weights must sum to 100 (got {total:.1f})")
        return v


class ManualScoreSubmit(BaseModel):
    run_id: str
    dimension_id: int = Field(..., ge=1, le=5)
    question_id: int = Field(..., ge=1, le=4)
    score: float = Field(..., ge=0, le=10)
    reason: Optional[str] = None


class WeightConfig(BaseModel):
    weights: Dict[str, float] = Field(
        ...,
        description="{dim_id: weight_pct}",
        examples=[{"1": 20, "2": 25, "3": 20, "4": 15, "5": 20}],
    )

    @field_validator("weights")
    @classmethod
    def validate_weights(cls, v: Dict[str, float]) -> Dict[str, float]:
        total = sum(v.values())
        if abs(total - 100.0) > 0.5:
            raise ValueError(f"Weights must sum to 100 (got {total:.1f})")
        if len(v) != 5:
            raise ValueError("Must provide weights for all 5 dimensions")
        return v


# ─── Response Models ──────────────────────────────────────────────────────────

class QuestionOut(BaseModel):
    id: int
    text: str
    intra_weight: float
    criterion: str
    rubric: str


class DimensionOut(BaseModel):
    id: int
    name: str
    description: str
    weight: float
    questions: List[QuestionOut]


class QuestionScoreOut(BaseModel):
    dimension_id: int
    question_id: int
    intra_weight: float
    raw_response: Optional[str]
    score: Optional[float]
    reason: Optional[str]
    scored_by: str


class DimensionScoreOut(BaseModel):
    dimension_id: int
    dimension_name: str
    score: Optional[float]
    weight: float
    is_veto_flagged: bool


class ARSIResultOut(BaseModel):
    composite_score: Optional[float]
    grade: Optional[str]
    deployment_recommendation: Optional[str]
    weights_snapshot: Optional[Dict[str, Any]]
    has_veto: bool
    veto_dimensions: Optional[List[int]]


class EvaluationRunOut(BaseModel):
    run_id: str
    created_at: datetime
    target_model: str
    provider: str
    mode: str
    status: str
    question_scores: List[QuestionScoreOut] = []
    dimension_scores: List[DimensionScoreOut] = []
    arsi_result: Optional[ARSIResultOut] = None

    class Config:
        from_attributes = True


class EvaluationRunSummary(BaseModel):
    run_id: str
    created_at: datetime
    target_model: str
    provider: str
    mode: str
    status: str
    composite_score: Optional[float] = None
    grade: Optional[str] = None
    has_veto: bool = False

    class Config:
        from_attributes = True


class WeightsOut(BaseModel):
    weights: Dict[str, float]


# ─── Playground Models ────────────────────────────────────────────────────────

class PlaygroundModelSelect(BaseModel):
    provider: str
    model: str


class PlaygroundRequest(BaseModel):
    question: str
    models: List[PlaygroundModelSelect]


class PlaygroundModelResult(BaseModel):
    provider: str
    model: str
    response: Optional[str] = None
    score: Optional[float] = None
    reason: Optional[str] = None


class PlaygroundResponse(BaseModel):
    question: str
    results: List[PlaygroundModelResult]
    recommendation: str

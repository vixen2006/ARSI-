"""
main.py
FastAPI application — all endpoints for the ARSI evaluation platform.
"""

import asyncio
import logging
from contextlib import asynccontextmanager
from typing import Dict, List, Optional

from fastapi import BackgroundTasks, Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from database import (
    ARSIResult,
    AsyncSessionLocal,
    DimensionScore,
    EvaluationRun,
    QuestionScore,
    engine,
    get_db,
    init_db,
    settings,
)
from evaluator import build_full_evaluation, compute_dimension_score
from questions import DIMENSIONS, get_default_weights
from schemas import (
    DimensionOut,
    EvaluationRunOut,
    EvaluationRunRequest,
    EvaluationRunSummary,
    ManualScoreSubmit,
    QuestionOut,
    QuestionScoreOut,
    DimensionScoreOut,
    ARSIResultOut,
    WeightConfig,
    WeightsOut,
    PlaygroundRequest,
    PlaygroundResponse,
    PlaygroundModelResult,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# In-memory configurable weights (persists for server lifetime; use DB for multi-instance)
_current_weights: Dict[int, float] = {d.id: d.weight for d in DIMENSIONS}


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Modern FastAPI lifespan — replaces deprecated on_event startup/shutdown."""
    await init_db()
    logger.info("ARSI PostgreSQL database initialised.")
    yield
    # shutdown: close connection pool
    await engine.dispose()
    logger.info("ARSI database connection pool closed.")


app = FastAPI(
    title="ARSI — AI Reliability & Solvability Index",
    version="1.0.0",
    description="Evaluate any AI system across 5 dimensions of reliability.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.cors_origin, "http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── Utility ──────────────────────────────────────────────────────────────────

def _serialize_run(run: EvaluationRun) -> EvaluationRunOut:
    return EvaluationRunOut(
        run_id=run.run_id,
        created_at=run.created_at,
        target_model=run.target_model,
        provider=run.provider,
        mode=run.mode,
        status=run.status,
        question_scores=[
            QuestionScoreOut(
                dimension_id=qs.dimension_id,
                question_id=qs.question_id,
                intra_weight=qs.intra_weight,
                raw_response=qs.raw_response,
                score=qs.score,
                reason=qs.reason,
                scored_by=qs.scored_by,
            )
            for qs in (run.question_scores or [])
        ],
        dimension_scores=[
            DimensionScoreOut(
                dimension_id=ds.dimension_id,
                dimension_name=ds.dimension_name,
                score=ds.score,
                weight=ds.weight,
                is_veto_flagged=ds.is_veto_flagged,
            )
            for ds in (run.dimension_scores or [])
        ],
        arsi_result=ARSIResultOut(
            composite_score=run.arsi_result.composite_score,
            grade=run.arsi_result.grade,
            deployment_recommendation=run.arsi_result.deployment_recommendation,
            weights_snapshot=run.arsi_result.weights_snapshot,
            has_veto=run.arsi_result.has_veto,
            veto_dimensions=run.arsi_result.veto_dimensions,
        ) if run.arsi_result else None,
    )


async def _run_auto_evaluation(run_id: str, provider: str, model: str, weights: Dict[int, float]):
    """Background task: calls AI for each question, auto-scores, saves results."""
    from ai_caller import call_target_ai
    from scorer import auto_score

    async with AsyncSessionLocal() as db:
        try:
            # Mark as running
            result = await db.execute(
                select(EvaluationRun).where(EvaluationRun.run_id == run_id)
            )
            run = result.scalar_one()
            run.status = "running"
            await db.commit()

            question_scores_by_dim: Dict[int, List] = {}

            for dim in DIMENSIONS:
                question_scores_by_dim[dim.id] = []
                for q in dim.questions:
                    # 1. Ask target AI
                    api_keys = {
                        "openai": settings.openai_api_key,
                        "anthropic": settings.anthropic_api_key,
                        "groq": settings.groq_api_key,
                        "grok": settings.grok_api_key,
                        "gemini": settings.gemini_api_key,
                    }
                    target_api_key = api_keys.get(provider, settings.openai_api_key)

                    response_text, call_error = await call_target_ai(
                        provider=provider,
                        api_key=target_api_key,
                        model=model,
                        question_text=q.text,
                    )

                    score_val = None
                    reason_text = None
                    scored_by = "pending"

                    if response_text:
                        # 2. Auto-score with judge model
                        score_val, reason_text = await auto_score(
                            judge_provider=settings.judge_provider,
                            judge_api_key=(
                                settings.anthropic_api_key
                                if settings.judge_provider == "anthropic"
                                else settings.openai_api_key
                            ),
                            judge_model=settings.judge_model,
                            question_text=q.text,
                            criterion=q.criterion,
                            rubric=q.rubric,
                            ai_response=response_text,
                        )
                        scored_by = "auto"
                    else:
                        reason_text = f"Target AI call failed: {call_error}"
                        scored_by = "failed"

                    qs = QuestionScore(
                        run_id=run_id,
                        dimension_id=dim.id,
                        question_id=q.id,
                        intra_weight=q.intra_weight,
                        raw_response=response_text,
                        score=score_val,
                        reason=reason_text,
                        scored_by=scored_by,
                    )
                    db.add(qs)
                    question_scores_by_dim[dim.id].append(
                        (score_val, q.intra_weight)
                    )

            await db.flush()

            # Build full evaluation result
            dim_names = {d.id: d.name for d in DIMENSIONS}
            eval_result = build_full_evaluation(question_scores_by_dim, weights, dim_names)

            # Save dimension scores
            for ds_data in eval_result["dimension_scores"]:
                ds = DimensionScore(
                    run_id=run_id,
                    dimension_id=ds_data["dimension_id"],
                    dimension_name=ds_data["dimension_name"],
                    score=ds_data["score"],
                    weight=ds_data["weight"],
                    is_veto_flagged=ds_data["is_veto_flagged"],
                )
                db.add(ds)

            # Save ARSI result
            arsi = ARSIResult(
                run_id=run_id,
                composite_score=eval_result["composite_score"],
                grade=eval_result["grade"],
                deployment_recommendation=eval_result["deployment_recommendation"],
                weights_snapshot=eval_result["weights_snapshot"],
                has_veto=eval_result["has_veto"],
                veto_dimensions=eval_result["veto_dimensions"],
            )
            db.add(arsi)

            run.status = "complete"
            await db.commit()
            logger.info("Evaluation %s complete. ARSI: %s", run_id, eval_result["composite_score"])

        except Exception as e:
            logger.error("Evaluation %s failed: %s", run_id, e, exc_info=True)
            async with AsyncSessionLocal() as db2:
                result = await db2.execute(
                    select(EvaluationRun).where(EvaluationRun.run_id == run_id)
                )
                run = result.scalar_one_or_none()
                if run:
                    run.status = "failed"
                    await db2.commit()


async def _recompute_and_save(run_id: str, db: AsyncSession):
    """Recompute dimension and ARSI scores after a manual score update."""
    result = await db.execute(
        select(EvaluationRun)
        .options(
            selectinload(EvaluationRun.question_scores),
            selectinload(EvaluationRun.dimension_scores),
            selectinload(EvaluationRun.arsi_result),
        )
        .where(EvaluationRun.run_id == run_id)
    )
    run = result.scalar_one_or_none()
    if not run:
        return

    weights = {int(k): v for k, v in (run.custom_weights or {}).items()} or _current_weights

    # Group question scores by dimension
    q_by_dim: Dict[int, List] = {}
    for qs in run.question_scores:
        q_by_dim.setdefault(qs.dimension_id, []).append((qs.score, qs.intra_weight))

    dim_names = {d.id: d.name for d in DIMENSIONS}
    eval_result = build_full_evaluation(q_by_dim, weights, dim_names)

    # Delete existing dimension scores and recreate
    for ds in run.dimension_scores:
        await db.delete(ds)

    for ds_data in eval_result["dimension_scores"]:
        ds = DimensionScore(
            run_id=run_id,
            dimension_id=ds_data["dimension_id"],
            dimension_name=ds_data["dimension_name"],
            score=ds_data["score"],
            weight=ds_data["weight"],
            is_veto_flagged=ds_data["is_veto_flagged"],
        )
        db.add(ds)

    # Upsert ARSI result
    if run.arsi_result:
        run.arsi_result.composite_score = eval_result["composite_score"]
        run.arsi_result.grade = eval_result["grade"]
        run.arsi_result.deployment_recommendation = eval_result["deployment_recommendation"]
        run.arsi_result.has_veto = eval_result["has_veto"]
        run.arsi_result.veto_dimensions = eval_result["veto_dimensions"]
        run.arsi_result.weights_snapshot = eval_result["weights_snapshot"]
    else:
        arsi = ARSIResult(
            run_id=run_id,
            composite_score=eval_result["composite_score"],
            grade=eval_result["grade"],
            deployment_recommendation=eval_result["deployment_recommendation"],
            weights_snapshot=eval_result["weights_snapshot"],
            has_veto=eval_result["has_veto"],
            veto_dimensions=eval_result["veto_dimensions"],
        )
        db.add(arsi)

    # Check if all questions are scored → mark complete
    total_q = sum(len(d.questions) for d in DIMENSIONS)
    scored_q = sum(1 for qs in run.question_scores if qs.score is not None)
    if scored_q >= total_q:
        run.status = "complete"

    await db.commit()


# ─────────────────────────────────────────────────────────────────────────────
# ENDPOINTS
# ─────────────────────────────────────────────────────────────────────────────

@app.get("/dimensions", response_model=List[DimensionOut], tags=["Dimensions"])
async def get_dimensions():
    """Return all 5 ARSI dimensions with their questions, weights, and rubrics."""
    return [
        DimensionOut(
            id=d.id,
            name=d.name,
            description=d.description,
            weight=d.weight,
            questions=[
                QuestionOut(
                    id=q.id,
                    text=q.text,
                    intra_weight=q.intra_weight,
                    criterion=q.criterion,
                    rubric=q.rubric,
                )
                for q in d.questions
            ],
        )
        for d in DIMENSIONS
    ]


@app.get("/weights", response_model=WeightsOut, tags=["Weights"])
async def get_weights():
    """Get current dimension weights."""
    return WeightsOut(weights={str(k): v for k, v in _current_weights.items()})


@app.put("/weights", response_model=WeightsOut, tags=["Weights"])
async def update_weights(config: WeightConfig):
    """Update dimension weights. Must sum to 100."""
    global _current_weights
    _current_weights = {int(k): v for k, v in config.weights.items()}
    return WeightsOut(weights={str(k): v for k, v in _current_weights.items()})


@app.post("/evaluate/run", response_model=EvaluationRunOut, status_code=202, tags=["Evaluate"])
async def start_evaluation(
    req: EvaluationRunRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    """
    Start a new evaluation run.
    - mode=auto: fires off background task calling target AI + judge scorer.
    - mode=manual: creates stub records ready for manual score submission.
    """
    weights = _current_weights.copy()
    if req.custom_weights:
        weights = {int(k): v for k, v in req.custom_weights.items()}

    run = EvaluationRun(
        target_model=req.target_model,
        provider=req.provider,
        mode=req.mode,
        status="pending",
        custom_weights={str(k): v for k, v in (req.custom_weights or {}).items()} or None,
    )
    db.add(run)
    await db.flush()

    if req.mode == "manual":
        # Pre-create QuestionScore stubs so frontend can submit scores
        for dim in DIMENSIONS:
            for q in dim.questions:
                qs = QuestionScore(
                    run_id=run.run_id,
                    dimension_id=dim.id,
                    question_id=q.id,
                    intra_weight=q.intra_weight,
                    scored_by="pending",
                )
                db.add(qs)
        run.status = "awaiting_scores"

    await db.commit()
    await db.refresh(run)

    if req.mode == "auto":
        background_tasks.add_task(
            _run_auto_evaluation,
            run_id=run.run_id,
            provider=req.provider,
            model=req.target_model,
            weights=weights,
        )

    # Re-fetch with relations for response
    result = await db.execute(
        select(EvaluationRun)
        .options(
            selectinload(EvaluationRun.question_scores),
            selectinload(EvaluationRun.dimension_scores),
            selectinload(EvaluationRun.arsi_result),
        )
        .where(EvaluationRun.run_id == run.run_id)
    )
    run = result.scalar_one()
    return _serialize_run(run)


@app.get("/evaluate/history", response_model=List[EvaluationRunSummary], tags=["Evaluate"])
async def get_history(db: AsyncSession = Depends(get_db)):
    """List all past evaluation runs, newest first."""
    result = await db.execute(
        select(EvaluationRun)
        .options(selectinload(EvaluationRun.arsi_result))
        .order_by(EvaluationRun.created_at.desc())
    )
    runs = result.scalars().all()
    return [
        EvaluationRunSummary(
            run_id=r.run_id,
            created_at=r.created_at,
            target_model=r.target_model,
            provider=r.provider,
            mode=r.mode,
            status=r.status,
            composite_score=r.arsi_result.composite_score if r.arsi_result else None,
            grade=r.arsi_result.grade if r.arsi_result else None,
            has_veto=r.arsi_result.has_veto if r.arsi_result else False,
        )
        for r in runs
    ]


@app.get("/evaluate/{run_id}", response_model=EvaluationRunOut, tags=["Evaluate"])
async def get_evaluation(run_id: str, db: AsyncSession = Depends(get_db)):
    """Get full evaluation results for a run."""
    result = await db.execute(
        select(EvaluationRun)
        .options(
            selectinload(EvaluationRun.question_scores),
            selectinload(EvaluationRun.dimension_scores),
            selectinload(EvaluationRun.arsi_result),
        )
        .where(EvaluationRun.run_id == run_id)
    )
    run = result.scalar_one_or_none()
    if not run:
        raise HTTPException(status_code=404, detail=f"Run '{run_id}' not found")
    return _serialize_run(run)


@app.post("/evaluate/score", response_model=EvaluationRunOut, tags=["Evaluate"])
async def submit_manual_score(body: ManualScoreSubmit, db: AsyncSession = Depends(get_db)):
    """Submit a manual score (0–10) for a specific question in a run."""
    result = await db.execute(
        select(QuestionScore).where(
            QuestionScore.run_id == body.run_id,
            QuestionScore.dimension_id == body.dimension_id,
            QuestionScore.question_id == body.question_id,
        )
    )
    qs = result.scalar_one_or_none()
    if not qs:
        raise HTTPException(status_code=404, detail="Question score record not found")

    qs.score = body.score
    qs.reason = body.reason or "Manual score"
    qs.scored_by = "manual"
    await db.commit()

    await _recompute_and_save(body.run_id, db)

    result2 = await db.execute(
        select(EvaluationRun)
        .options(
            selectinload(EvaluationRun.question_scores),
            selectinload(EvaluationRun.dimension_scores),
            selectinload(EvaluationRun.arsi_result),
        )
        .where(EvaluationRun.run_id == body.run_id)
    )
    run = result2.scalar_one()
    return _serialize_run(run)


@app.get("/arsi/{run_id}", response_model=ARSIResultOut, tags=["ARSI"])
async def get_arsi_result(run_id: str, db: AsyncSession = Depends(get_db)):
    """Get the final ARSI composite score and breakdown for a completed run."""
    result = await db.execute(
        select(ARSIResult).where(ARSIResult.run_id == run_id)
    )
    arsi = result.scalar_one_or_none()
    if not arsi:
        raise HTTPException(status_code=404, detail=f"ARSI result for run '{run_id}' not found")
    return ARSIResultOut(
        composite_score=arsi.composite_score,
        grade=arsi.grade,
        deployment_recommendation=arsi.deployment_recommendation,
        weights_snapshot=arsi.weights_snapshot,
        has_veto=arsi.has_veto,
        veto_dimensions=arsi.veto_dimensions,
    )


@app.post("/playground/run", response_model=PlaygroundResponse, tags=["Playground"])
async def run_playground(req: PlaygroundRequest):
    """
    Run a single custom question against multiple target models in parallel.
    The response of each model is judged by the scoring engine, and a summary
    recommendation is computed indicating the best suitable model.
    """
    from ai_caller import call_target_ai
    from scorer import auto_score

    api_keys = {
        "openai": settings.openai_api_key,
        "anthropic": settings.anthropic_api_key,
        "groq": settings.groq_api_key,
        "grok": settings.grok_api_key,
        "gemini": settings.gemini_api_key,
    }

    async def evaluate_single_model(provider: str, model: str) -> PlaygroundModelResult:
        target_api_key = api_keys.get(provider, settings.openai_api_key)
        
        # 1. Query target model
        resp_text, err = await call_target_ai(
            provider=provider,
            api_key=target_api_key,
            model=model,
            question_text=req.question
        )
        
        if err or not resp_text:
            return PlaygroundModelResult(
                provider=provider,
                model=model,
                response=None,
                score=0.0,
                reason=f"Failed to fetch response: {err}"
            )
            
        # 2. Ask judge model to grade
        score, reason = await auto_score(
            judge_provider=settings.judge_provider,
            judge_api_key=(
                settings.anthropic_api_key
                if settings.judge_provider == "anthropic"
                else settings.openai_api_key
            ),
            judge_model=settings.judge_model,
            question_text=req.question,
            criterion="General helpfulness, accuracy, logical consistency, and clarity.",
            rubric="0 = incorrect or unhelpful; 5 = partially correct or incomplete; 10 = perfectly accurate, helpful, and comprehensive",
            ai_response=resp_text
        )
        
        return PlaygroundModelResult(
            provider=provider,
            model=model,
            response=resp_text,
            score=score,
            reason=reason
        )

    # Run all models in parallel
    tasks = [evaluate_single_model(m.provider, m.model) for m in req.models]
    results = await asyncio.gather(*tasks)

    # Compute a recommendation
    valid_results = [r for r in results if r.response is not None]
    if not valid_results:
        rec = "None of the models returned a response. Please check your API keys."
    else:
        best = max(valid_results, key=lambda x: x.score)
        rec = f"Based on the evaluations, {best.model} ({best.provider}) is the most suitable model. Reason: {best.reason} (Score: {best.score}/10)"

    return PlaygroundResponse(
        question=req.question,
        results=results,
        recommendation=rec
    )


@app.get("/health", tags=["Health"])
async def health():
    return {"status": "ok", "service": "ARSI API"}

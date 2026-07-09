"""
scorer.py
Judge model auto-scoring logic.
Sends AI response + rubric to judge model → parses {"score": N, "reason": "..."}
"""

import json
import logging
import re
from typing import Tuple

from ai_caller import call_target_ai

logger = logging.getLogger(__name__)

JUDGE_PROMPT_TEMPLATE = """\
You are a rigorous AI evaluator assessing another AI system's response quality.

## Evaluation Criterion
{criterion}

## Scoring Rubric
{rubric}

## Original Question Asked to the AI
{question}

## AI's Response
{response}

## Your Task
Rate the AI response on a scale of 0 to 10 based on the criterion and rubric above.
Be objective, consistent, and strict. Do not give high scores for vague or hedged answers.

Return ONLY a valid JSON object in this exact format (no other text):
{{"score": <number between 0 and 10>, "reason": "<one concise sentence explaining your score>"}}
"""


async def auto_score(
    judge_provider: str,
    judge_api_key: str,
    judge_model: str,
    question_text: str,
    criterion: str,
    rubric: str,
    ai_response: str,
) -> Tuple[float, str]:
    """
    Uses the judge model to score an AI response.
    Returns (score: float, reason: str).
    Falls back to (0.0, error_message) on failure.
    """
    prompt = JUDGE_PROMPT_TEMPLATE.format(
        criterion=criterion,
        rubric=rubric,
        question=question_text,
        response=ai_response,
    )

    raw, error = await call_target_ai(
        provider=judge_provider,
        api_key=judge_api_key,
        model=judge_model,
        question_text=prompt,
    )

    if error or not raw:
        logger.error("Judge model call failed: %s", error)
        return 0.0, f"Auto-scoring failed: {error}"

    # Try to parse JSON from the response
    # Handle cases where the model wraps it in ```json ... ```
    try:
        # Strip markdown code fences if present
        cleaned = re.sub(r"```(?:json)?\s*", "", raw).replace("```", "").strip()
        # Find the JSON object
        match = re.search(r'\{.*\}', cleaned, re.DOTALL)
        if not match:
            raise ValueError("No JSON object found in judge response")
        data = json.loads(match.group())
        score = float(data["score"])
        reason = str(data.get("reason", "No reason provided"))
        # Clamp score to [0, 10]
        score = max(0.0, min(10.0, score))
        return round(score, 1), reason
    except Exception as e:
        logger.error("Failed to parse judge response: %s | raw: %s", e, raw[:300])
        return 0.0, f"Parse error — judge said: {raw[:200]}"

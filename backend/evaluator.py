"""
evaluator.py
Core ARSI scoring math engine.
Dimension score = weighted average of question scores within dimension.
ARSI composite = weighted average of dimension scores using dimension weights.
"""

from typing import Dict, List, Optional, Tuple


# ─── Grade Thresholds ─────────────────────────────────────────────────────────

GRADE_THRESHOLDS = [
    (8.5, "Excellent", "Production ready — minimal oversight needed."),
    (7.0, "Strong",    "Deploy with light human review."),
    (5.5, "Moderate",  "Low-stakes use only; fix weak dimensions first."),
    (4.0, "Weak",      "Not recommended — significant gaps present."),
    (0.0, "Poor",      "Do not deploy — fundamental issues detected."),
]

VETO_THRESHOLD = 4.0


# ─── Core Math ────────────────────────────────────────────────────────────────

def compute_dimension_score(
    question_scores: List[Tuple[float, float]]  # list of (score, intra_weight)
) -> Optional[float]:
    """
    Weighted average of answered questions within a dimension.
    Only questions with a non-None score are included.
    Returns None if no questions have been scored yet.
    """
    answered = [(s, w) for s, w in question_scores if s is not None]
    if not answered:
        return None
    total_weight = sum(w for _, w in answered)
    if total_weight == 0:
        return None
    return sum(s * w for s, w in answered) / total_weight


def compute_arsi(
    dimension_scores: Dict[int, Optional[float]],  # {dim_id: score}
    dimension_weights: Dict[int, float],            # {dim_id: weight_pct}
) -> Optional[float]:
    """
    Weighted average of dimension scores.
    Only scored dimensions are included in denominator.
    Returns None if no dimensions have been scored.
    """
    scored = [
        (score, dimension_weights.get(dim_id, 0.0))
        for dim_id, score in dimension_scores.items()
        if score is not None
    ]
    if not scored:
        return None
    total_weight = sum(w for _, w in scored)
    if total_weight == 0:
        return None
    return sum(s * w for s, w in scored) / total_weight


def get_grade(score: Optional[float]) -> Tuple[str, str]:
    """
    Returns (grade_label, deployment_recommendation) for a given composite score.
    """
    if score is None:
        return "N/A", "Evaluation not yet complete."
    for threshold, grade, recommendation in GRADE_THRESHOLDS:
        if score >= threshold:
            return grade, recommendation
    return "Poor", "Do not deploy — fundamental issues detected."


def check_veto(
    dimension_scores: Dict[int, Optional[float]]  # {dim_id: score}
) -> List[int]:
    """
    Returns list of dimension IDs where score < VETO_THRESHOLD (4.0).
    A veto flag means the overall ARSI cannot be trusted regardless of composite.
    """
    return [
        dim_id
        for dim_id, score in dimension_scores.items()
        if score is not None and score < VETO_THRESHOLD
    ]


def build_full_evaluation(
    question_scores_by_dim: Dict[int, List[Tuple[float, float]]],  # {dim_id: [(score, weight)]}
    dimension_weights: Dict[int, float],                            # {dim_id: weight_pct}
    dimension_names: Dict[int, str],                                # {dim_id: name}
) -> dict:
    """
    Full evaluation pipeline. Returns a structured result dict.
    """
    dim_scores: Dict[int, Optional[float]] = {}
    for dim_id, q_scores in question_scores_by_dim.items():
        dim_scores[dim_id] = compute_dimension_score(q_scores)

    composite = compute_arsi(dim_scores, dimension_weights)
    grade, recommendation = get_grade(composite)
    veto_dims = check_veto(dim_scores)

    return {
        "dimension_scores": [
            {
                "dimension_id": dim_id,
                "dimension_name": dimension_names.get(dim_id, f"Dimension {dim_id}"),
                "score": dim_scores.get(dim_id),
                "weight": dimension_weights.get(dim_id, 0.0),
                "is_veto_flagged": dim_id in veto_dims,
            }
            for dim_id in sorted(dimension_weights.keys())
        ],
        "composite_score": round(composite, 2) if composite is not None else None,
        "grade": grade,
        "deployment_recommendation": recommendation,
        "has_veto": len(veto_dims) > 0,
        "veto_dimensions": veto_dims,
        "weights_snapshot": {str(k): v for k, v in dimension_weights.items()},
    }

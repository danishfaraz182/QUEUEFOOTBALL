from typing import Optional, Dict, Any, List
from datetime import datetime
from pydantic import BaseModel

class MetricSummary(BaseModel):
    precision: float
    recall: float
    f1_score: float
    total_samples: int
    true_positives: int
    false_positives: int
    false_negatives: int
    true_negatives: int
    inconclusive_count: int

class EvaluationSummaryResponse(BaseModel):
    dataset_name: str
    model_version: str
    evaluation_date: str
    player_detection: MetricSummary
    ball_detection: MetricSummary
    offside_classification: MetricSummary
    timing_error_ms: float
    counterfactual_stability_pct: float
    inconclusive_rate_pct: float
    performance_by_angle: Dict[str, Dict[str, float]]
    confusion_matrix: List[List[int]]
    notes: List[str]

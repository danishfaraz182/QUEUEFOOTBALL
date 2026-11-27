from typing import Optional, Dict, Any, List
from datetime import datetime
from pydantic import BaseModel

class ScenarioRunRequest(BaseModel):
    incident_id: str
    custom_pass_frame: Optional[int] = None
    position_offsets_m: Optional[List[float]] = [-0.3, -0.15, 0.0, 0.15, 0.3]
    timing_offsets_frames: Optional[List[int]] = [-2, -1, 0, 1, 2]

class ScenarioItem(BaseModel):
    id: Optional[str] = None
    scenario_name: str
    frame_index: int
    frame_offset: int
    timing_offset_ms: float
    position_perturbation_m: float
    computed_margin_m: float
    is_offside: bool
    result_changed: bool
    is_hypothetical: bool
    rationale: str

class CounterfactualReport(BaseModel):
    incident_id: str
    baseline_frame: int
    baseline_margin_m: float
    baseline_offside: bool
    total_scenarios_evaluated: int
    flip_scenarios_count: int
    stability_score_pct: float
    stability_classification: str  # "Stable Decision", "Sensitive to Uncertainty", "Highly Volatile", "Stability not established"
    timing_sensitivity: str  # Low, Moderate, High
    position_sensitivity: str  # Low, Moderate, High
    recommendation: str
    scenarios: List[ScenarioItem]

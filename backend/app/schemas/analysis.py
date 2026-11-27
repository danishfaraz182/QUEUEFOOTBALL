from typing import Optional, Dict, Any, List
from pydantic import BaseModel

class BoundingBox(BaseModel):
    x1: float
    y1: float
    x2: float
    y2: float
    confidence: float
    class_id: int
    class_name: str
    track_id: Optional[int] = None
    team: Optional[str] = None  # attacking, defending, goalkeeper, referee, unknown
    color_rgb: Optional[List[int]] = None

class FrameDetections(BaseModel):
    frame_index: int
    timestamp_sec: float
    players: List[BoundingBox]
    ball: Optional[BoundingBox] = None
    referees: List[BoundingBox] = []

class OffsideAnalysisRequest(BaseModel):
    frame_index: int
    attacking_player_id: Optional[int] = None
    defending_team_name: Optional[str] = "defending"
    pass_frame_index: Optional[int] = None

class OffsideAnalysisResult(BaseModel):
    frame_index: int
    timestamp_sec: float
    pass_frame_selected: int
    attacker_id: Optional[int]
    attacker_point: Optional[List[float]]  # [x, y] in image coordinates
    attacker_pitch_coords: Optional[List[float]]  # [X, Y] in meters
    second_last_defender_id: Optional[int]
    defender_point: Optional[List[float]]
    defender_pitch_coords: Optional[List[float]]
    offside_line_start: Optional[List[float]]
    offside_line_end: Optional[List[float]]
    margin_meters: Optional[float]
    margin_pixels: Optional[float]
    is_offside: bool
    primary_assessment: str
    uncertainty_radius_m: float
    timing_sensitivity: str  # Low, Moderate, High
    position_sensitivity: str  # Low, Moderate, High
    overall_status: str  # e.g., Requires human review, High confidence onside, High confidence offside
    is_pitch_calibrated: bool
    limitations: List[str]

class BallContactRequest(BaseModel):
    candidate_frame: int
    window_size: int = 7  # analyze candidate_frame +/- 3 frames

class BallContactResult(BaseModel):
    candidate_frame: int
    verdict: str  # "Visible contact evidence", "Possible contact", "Contact not established", "Insufficient visual evidence"
    velocity_change: float
    direction_deflection_deg: float
    closest_player_id: Optional[int]
    distance_to_player_px: float
    trajectory_points: List[Dict[str, Any]]
    evidence_quality: str
    limitations: List[str]

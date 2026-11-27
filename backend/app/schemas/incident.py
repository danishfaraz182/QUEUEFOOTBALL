from typing import Optional, Dict, Any, List
from datetime import datetime
from pydantic import BaseModel

class IncidentBase(BaseModel):
    video_id: str
    timestamp_sec: float
    frame_index: int
    incident_type: str = "offside"
    title: str = "Detected Incident"
    description: str = ""

class IncidentCreate(IncidentBase):
    ai_assessment: str = "Requires Review"
    margin_meters: Optional[float] = None
    status: str = "detected"
    evidence_metadata: Dict[str, Any] = {}
    uncertainty_metadata: Dict[str, Any] = {}
    model_version: str = "YOLOv8n-RefVision-v1.0"
    preview_frame_path: Optional[str] = None

class IncidentUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    ai_assessment: Optional[str] = None
    margin_meters: Optional[float] = None
    status: Optional[str] = None
    evidence_metadata: Optional[Dict[str, Any]] = None
    uncertainty_metadata: Optional[Dict[str, Any]] = None

class IncidentResponse(BaseModel):
    id: str
    video_id: str
    timestamp_sec: float
    frame_index: int
    incident_type: str
    title: str
    description: str
    ai_assessment: str
    margin_meters: Optional[float]
    status: str
    evidence_metadata: Dict[str, Any]
    uncertainty_metadata: Dict[str, Any]
    model_version: str
    preview_frame_path: Optional[str]
    created_at: datetime
    video_filename: Optional[str] = None

    model_config = {"from_attributes": True}

from typing import Optional, Dict, Any, List
from datetime import datetime
from pydantic import BaseModel, Field

class VideoBase(BaseModel):
    original_filename: str

class VideoCreate(VideoBase):
    stored_filename: str
    file_path: str
    duration_sec: float
    fps: float
    frame_count: int
    width: int
    height: int

class PitchCalibrationPoint(BaseModel):
    image_x: float
    image_y: float
    pitch_x: float  # In meters
    pitch_y: float  # In meters
    name: str

class PitchCalibrationRequest(BaseModel):
    points: List[PitchCalibrationPoint]
    pitch_length: float = 105.0
    pitch_width: float = 68.0

class VideoResponse(BaseModel):
    id: str
    original_filename: str
    stored_filename: str
    duration_sec: float
    fps: float
    frame_count: int
    width: int
    height: int
    processing_status: str
    progress_pct: int
    error_message: Optional[str] = None
    calibration_data: Optional[Dict[str, Any]] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}

class VideoStatusResponse(BaseModel):
    id: str
    processing_status: str
    progress_pct: int
    error_message: Optional[str] = None

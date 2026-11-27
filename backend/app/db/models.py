import uuid
from datetime import datetime
from sqlalchemy import Column, String, Float, Integer, Boolean, DateTime, ForeignKey, JSON, Text
from sqlalchemy.orm import relationship
from app.db.database import Base

class Video(Base):
    __tablename__ = "videos"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    original_filename = Column(String(255), nullable=False)
    stored_filename = Column(String(255), nullable=False)
    file_path = Column(String(512), nullable=False)
    duration_sec = Column(Float, default=0.0)
    fps = Column(Float, default=25.0)
    frame_count = Column(Integer, default=0)
    width = Column(Integer, default=1280)
    height = Column(Integer, default=720)
    processing_status = Column(String(50), default="uploaded")  # uploaded, processing, completed, failed
    progress_pct = Column(Integer, default=0)
    error_message = Column(Text, nullable=True)
    calibration_data = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    incidents = relationship("Incident", back_populates="video", cascade="all, delete-orphan")

class Incident(Base):
    __tablename__ = "incidents"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    video_id = Column(String(36), ForeignKey("videos.id", ondelete="CASCADE"), nullable=False)
    timestamp_sec = Column(Float, nullable=False, default=0.0)
    frame_index = Column(Integer, nullable=False, default=0)
    incident_type = Column(String(50), nullable=False, default="offside")  # offside, ball_touch, foul_challenge
    title = Column(String(255), default="Detected Incident")
    description = Column(Text, default="")
    ai_assessment = Column(String(100), default="Requires Review")
    margin_meters = Column(Float, nullable=True)
    status = Column(String(50), default="detected")  # detected, processing, evidence_available, potential_issue, inconclusive, requires_review, reviewed_by_human
    evidence_metadata = Column(JSON, default=dict)
    uncertainty_metadata = Column(JSON, default=dict)
    model_version = Column(String(50), default="YOLOv8n-RefVision-v1.0")
    preview_frame_path = Column(String(512), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    video = relationship("Video", back_populates="incidents")
    scenarios = relationship("CounterfactualScenario", back_populates="incident", cascade="all, delete-orphan")
    reviews = relationship("Review", back_populates="incident", cascade="all, delete-orphan")

class CounterfactualScenario(Base):
    __tablename__ = "counterfactual_scenarios"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    incident_id = Column(String(36), ForeignKey("incidents.id", ondelete="CASCADE"), nullable=False)
    scenario_name = Column(String(100), nullable=False)
    frame_offset = Column(Integer, default=0)
    timing_offset_ms = Column(Float, default=0.0)
    position_perturbation_m = Column(Float, default=0.0)
    computed_margin_m = Column(Float, default=0.0)
    is_offside = Column(Boolean, default=False)
    result_changed = Column(Boolean, default=False)
    is_hypothetical = Column(Boolean, default=True)
    rationale = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow)
    
    incident = relationship("Incident", back_populates="scenarios")

class Review(Base):
    __tablename__ = "reviews"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    incident_id = Column(String(36), ForeignKey("incidents.id", ondelete="CASCADE"), nullable=False)
    reviewer_name = Column(String(100), default="Referee Reviewer")
    reviewer_verdict = Column(String(50), nullable=False)  # Correct, Incorrect, Inconclusive, More footage required
    rule_reference = Column(String(100), default="IFAB Law 11")
    reviewer_confidence = Column(String(20), default="High")  # High, Medium, Low
    alternative_interpretation = Column(Text, nullable=True)
    notes = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow)
    
    incident = relationship("Incident", back_populates="reviews")

class EvaluationRun(Base):
    __tablename__ = "evaluation_runs"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    dataset_name = Column(String(100), nullable=False)
    model_version = Column(String(50), nullable=False)
    metrics = Column(JSON, default=dict)
    sample_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

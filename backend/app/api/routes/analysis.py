from typing import Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.repository import VideoRepository
from app.services.analysis_service import AnalysisService, FRAME_DETECTION_CACHE
from app.services.video_service import VideoService
from app.ai.detector import detector
from app.ai.pitch_geometry import PitchCalibrator
from app.ai.offside_analyzer import OffsideAnalyzer
from app.ai.contact_analyzer import contact_analyzer
from app.schemas.analysis import OffsideAnalysisRequest, OffsideAnalysisResult, BallContactRequest, BallContactResult, BoundingBox

router = APIRouter()

@router.post("/videos/{video_id}/analyze")
def trigger_analysis(
    video_id: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    video = VideoRepository.get_by_id(db, video_id)
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    background_tasks.add_task(AnalysisService.process_video_background, video_id)
    return {
        "status": "processing_started",
        "video_id": video_id,
        "message": "Computer vision detection and tracking pipeline initialized."
    }

@router.get("/videos/{video_id}/frame-detections/{frame_idx}")
def get_frame_detections(
    video_id: str,
    frame_idx: int,
    db: Session = Depends(get_db)
):
    # Check cache first
    cached = AnalysisService.get_cached_frame_detections(video_id, frame_idx)
    if cached:
        return cached

    # Otherwise extract frame and run inference on-demand
    video = VideoRepository.get_by_id(db, video_id)
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    frame_bgr = VideoService.extract_frame(video.file_path, frame_idx)
    if frame_bgr is None:
        raise HTTPException(status_code=404, detail=f"Frame {frame_idx} not found")

    det_res = detector.detect_frame(frame_bgr, conf_thresh=0.25)
    fps = video.fps or 25.0

    result = {
        "frame_index": frame_idx,
        "timestamp_sec": round(frame_idx / fps, 3),
        "players": [p.model_dump() for p in det_res["players"]],
        "ball": det_res["ball"].model_dump() if det_res["ball"] else None,
        "referees": [r.model_dump() for r in det_res.get("referees", [])]
    }

    # Cache for subsequent timeline scrubbing
    if video_id not in FRAME_DETECTION_CACHE:
        FRAME_DETECTION_CACHE[video_id] = {}
    FRAME_DETECTION_CACHE[video_id][frame_idx] = result

    return result

@router.post("/videos/{video_id}/offside-reconstruct", response_model=OffsideAnalysisResult)
def reconstruct_offside(
    video_id: str,
    req: OffsideAnalysisRequest,
    db: Session = Depends(get_db)
):
    video = VideoRepository.get_by_id(db, video_id)
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    # Get detections for requested frame
    cached = AnalysisService.get_cached_frame_detections(video_id, req.frame_index)
    if not cached:
        frame_bgr = VideoService.extract_frame(video.file_path, req.frame_index)
        if frame_bgr is None:
            raise HTTPException(status_code=404, detail=f"Frame {req.frame_index} could not be extracted.")
        det_res = detector.detect_frame(frame_bgr, conf_thresh=0.25)
        players = det_res["players"]
        ball = det_res["ball"]
    else:
        players = [BoundingBox(**p) for p in cached["players"]]
        ball = BoundingBox(**cached["ball"]) if cached["ball"] else None

    calibrator = PitchCalibrator()
    if video.calibration_data and "points" in video.calibration_data:
        calibrator.calibrate_from_points(video.calibration_data["points"])
    else:
        calibrator.set_default_broadcast_perspective(video.width, video.height)

    analyzer = OffsideAnalyzer(calibrator)
    fps = video.fps or 25.0
    timestamp_s = round(req.frame_index / fps, 3)

    result = analyzer.analyze(
        frame_idx=req.frame_index,
        timestamp_sec=timestamp_s,
        players=players,
        ball=ball,
        pass_frame_idx=req.pass_frame_index or req.frame_index,
        target_attacker_id=req.attacking_player_id,
        img_width=video.width,
        img_height=video.height
    )

    return result

@router.post("/videos/{video_id}/contact-reconstruct", response_model=BallContactResult)
def reconstruct_contact(
    video_id: str,
    req: BallContactRequest,
    db: Session = Depends(get_db)
):
    video = VideoRepository.get_by_id(db, video_id)
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    # Extract ball trajectory from cache or run window
    half_win = req.window_size // 2
    start_f = max(0, req.candidate_frame - half_win)
    end_f = min(video.frame_count - 1, req.candidate_frame + half_win)

    ball_traj = []
    players_map = {}

    for f_idx in range(start_f, end_f + 1):
        cached = AnalysisService.get_cached_frame_detections(video_id, f_idx)
        if not cached:
            frame_bgr = VideoService.extract_frame(video.file_path, f_idx)
            if frame_bgr is not None:
                det = detector.detect_frame(frame_bgr, conf_thresh=0.25)
                if det["ball"]:
                    b = det["ball"]
                    ball_traj.append((f_idx, (b.x1 + b.x2) / 2.0, (b.y1 + b.y2) / 2.0))
                players_map[f_idx] = det["players"]
        else:
            if cached["ball"]:
                b = cached["ball"]
                ball_traj.append((f_idx, (b["x1"] + b["x2"]) / 2.0, (b["y1"] + b["y2"]) / 2.0))
            players_map[f_idx] = [BoundingBox(**p) for p in cached["players"]]

    res = contact_analyzer.analyze_contact(
        candidate_frame=req.candidate_frame,
        ball_trajectory=ball_traj,
        players_by_frame=players_map,
        window_size=req.window_size
    )

    return res

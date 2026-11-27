import cv2
from pathlib import Path
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, BackgroundTasks, Response
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.repository import VideoRepository
from app.services.video_service import VideoService
from app.services.analysis_service import AnalysisService
from app.schemas.video import VideoResponse, VideoStatusResponse, PitchCalibrationRequest
from app.core.config import settings
from app.core.logging import logger

router = APIRouter()

@router.post("/upload", response_model=VideoResponse)
async def upload_video(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    auto_analyze: bool = True,
    db: Session = Depends(get_db)
):
    try:
        file_id, stored_filename, metadata = await VideoService.save_upload(file)
        
        video_record = VideoRepository.create(
            db,
            {
                "id": file_id,
                "original_filename": file.filename or "uploaded_video.mp4",
                "stored_filename": stored_filename,
                "file_path": str(settings.UPLOAD_DIR / stored_filename),
                "duration_sec": metadata["duration_sec"],
                "fps": metadata["fps"],
                "frame_count": metadata["frame_count"],
                "width": metadata["width"],
                "height": metadata["height"],
                "processing_status": "uploaded",
                "progress_pct": 0
            }
        )

        if auto_analyze:
            background_tasks.add_task(AnalysisService.process_video_background, video_record.id)

        return video_record
    except Exception as e:
        logger.error(f"Error uploading video: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/load-demo", response_model=VideoResponse)
def load_demo_match(
    background_tasks: BackgroundTasks,
    auto_analyze: bool = True,
    db: Session = Depends(get_db)
):
    """
    Creates or reloads the synthetic broadcast football VAR demo video.
    """
    try:
        demo_path = VideoService.generate_demo_match_video()
        if not demo_path or not Path(demo_path).exists():
            raise HTTPException(status_code=500, detail="Failed to generate demo video.")

        meta = VideoService.extract_metadata(demo_path)
        existing = db.query(VideoRepository.get_all(db)).filter(
            lambda v: v.original_filename == "demo_football_var_incident.mp4"
        ) if False else None

        # Check if already in db
        videos = VideoRepository.get_all(db, limit=100)
        demo_video = next((v for v in videos if v.original_filename == "demo_football_var_incident.mp4"), None)

        if demo_video:
            if auto_analyze and demo_video.processing_status != "completed":
                background_tasks.add_task(AnalysisService.process_video_background, demo_video.id)
            return demo_video

        import uuid
        v_id = str(uuid.uuid4())
        record = VideoRepository.create(
            db,
            {
                "id": v_id,
                "original_filename": "demo_football_var_incident.mp4",
                "stored_filename": "demo_football_var_incident.mp4",
                "file_path": demo_path,
                "duration_sec": meta["duration_sec"],
                "fps": meta["fps"],
                "frame_count": meta["frame_count"],
                "width": meta["width"],
                "height": meta["height"],
                "processing_status": "uploaded",
                "progress_pct": 0
            }
        )

        if auto_analyze:
            background_tasks.add_task(AnalysisService.process_video_background, record.id)

        return record
    except Exception as e:
        logger.error(f"Error in load_demo_match: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("", response_model=List[VideoResponse])
def list_videos(limit: int = 50, skip: int = 0, db: Session = Depends(get_db)):
    return VideoRepository.get_all(db, limit=limit, skip=skip)

@router.get("/{video_id}", response_model=VideoResponse)
def get_video(video_id: str, db: Session = Depends(get_db)):
    video = VideoRepository.get_by_id(db, video_id)
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    return video

@router.get("/{video_id}/status", response_model=VideoStatusResponse)
def get_video_status(video_id: str, db: Session = Depends(get_db)):
    video = VideoRepository.get_by_id(db, video_id)
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    return VideoStatusResponse(
        id=video.id,
        processing_status=video.processing_status,
        progress_pct=video.progress_pct,
        error_message=video.error_message
    )

@router.get("/{video_id}/stream")
def stream_video(video_id: str, db: Session = Depends(get_db)):
    video = VideoRepository.get_by_id(db, video_id)
    if not video or not Path(video.file_path).exists():
        raise HTTPException(status_code=404, detail="Video media file not found")
    return FileResponse(
        path=video.file_path,
        media_type="video/mp4",
        filename=video.original_filename
    )

@router.get("/{video_id}/frames/{frame_idx}")
def get_frame(video_id: str, frame_idx: int, db: Session = Depends(get_db)):
    video = VideoRepository.get_by_id(db, video_id)
    if not video or not Path(video.file_path).exists():
        raise HTTPException(status_code=404, detail="Video file not found")

    frame_bgr = VideoService.extract_frame(video.file_path, frame_idx)
    if frame_bgr is None:
        raise HTTPException(status_code=404, detail=f"Frame {frame_idx} could not be decoded")

    success, encoded_jpg = cv2.imencode(".jpg", frame_bgr, [cv2.IMWRITE_JPEG_QUALITY, 85])
    if not success:
        raise HTTPException(status_code=500, detail="Failed to encode frame JPEG")

    return Response(content=encoded_jpg.tobytes(), media_type="image/jpeg")

@router.post("/{video_id}/calibrate", response_model=VideoResponse)
def calibrate_pitch(
    video_id: str,
    req: PitchCalibrationRequest,
    db: Session = Depends(get_db)
):
    video = VideoRepository.get_by_id(db, video_id)
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    points_data = [p.model_dump() for p in req.points]
    cal_data = {
        "points": points_data,
        "pitch_length": req.pitch_length,
        "pitch_width": req.pitch_width
    }
    updated = VideoRepository.update_calibration(db, video_id, cal_data)
    return updated

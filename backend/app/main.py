import os
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.core.config import settings
from app.core.logging import logger
from app.db.database import init_db, SessionLocal
from app.db.repository import VideoRepository
from app.services.video_service import VideoService
from app.services.analysis_service import AnalysisService
from app.api.routes import health, videos, analysis, incidents, counterfactual, reviews, evaluation

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize database tables
    logger.info("Initializing database...")
    init_db()

    # Pre-generate demo synthetic match incident if not present
    try:
        db = SessionLocal()
        existing_videos = VideoRepository.get_all(db, limit=5)
        if not existing_videos:
            logger.info("Preloading demo match video into system...")
            demo_path = VideoService.generate_demo_match_video()
            if demo_path and Path(demo_path).exists():
                meta = VideoService.extract_metadata(demo_path)
                import uuid
                v_id = str(uuid.uuid4())
                vid = VideoRepository.create(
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
                db.close()
                logger.info("Running initial inference on demo clip...")
                AnalysisService.process_video_background(v_id)
        else:
            db.close()
    except Exception as e:
        logger.warning(f"Demo video initialization notice: {e}")

    yield
    logger.info("Shutting down RefVision AI backend.")

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Football Decision Intelligence & Counterfactual Replay System",
    lifespan=lifespan
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static file mounts for video frames, exports, and uploads
app.mount("/static/frames", StaticFiles(directory=str(settings.FRAME_DIR)), name="frames")
app.mount("/static/exports", StaticFiles(directory=str(settings.EXPORTS_DIR)), name="exports")
app.mount("/static/videos", StaticFiles(directory=str(settings.UPLOAD_DIR)), name="videos")

# Mount API routes
app.include_router(health.router, prefix="/api", tags=["Health"])
app.include_router(videos.router, prefix="/api/videos", tags=["Videos"])
app.include_router(analysis.router, prefix="/api", tags=["Analysis"])
app.include_router(incidents.router, prefix="/api/incidents", tags=["Incidents"])
app.include_router(counterfactual.router, prefix="/api", tags=["Counterfactual"])
app.include_router(reviews.router, prefix="/api", tags=["Reviews"])
app.include_router(evaluation.router, prefix="/api/evaluation", tags=["Evaluation"])

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)

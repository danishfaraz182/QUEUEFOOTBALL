from pathlib import Path
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "RefVision AI"
    VERSION: str = "1.0.0"
    API_V1_PREFIX: str = "/api"
    
    # Base directories
    BASE_DIR: Path = Path(__file__).resolve().parent.parent.parent
    DATA_DIR: Path = BASE_DIR / "data"
    UPLOAD_DIR: Path = DATA_DIR / "videos"
    FRAME_DIR: Path = DATA_DIR / "frames"
    EXPORTS_DIR: Path = DATA_DIR / "exports"
    
    # Database
    DATABASE_URL: str = f"sqlite:///{BASE_DIR / 'refvision.db'}"
    
    # Models
    YOLO_MODEL_PATH: str = "yolov8n.pt"
    DETECTION_CONFIDENCE: float = 0.35
    IOU_THRESHOLD: float = 0.45
    
    # Video constraints
    ALLOWED_EXTENSIONS: set = {".mp4", ".mov", ".avi", ".mkv", ".webm"}
    MAX_FILE_SIZE_MB: int = 500
    MAX_FRAMES_PREVIEW: int = 600  # Process up to 600 frames (e.g. 20-25s clip) for responsive local inference
    
    # Offside & Pitch Geometry defaults (standard football pitch in meters)
    PITCH_LENGTH_METERS: float = 105.0
    PITCH_WIDTH_METERS: float = 68.0
    
    model_config = {"env_file": ".env", "extra": "ignore"}

settings = Settings()

# Ensure directories exist
settings.DATA_DIR.mkdir(parents=True, exist_ok=True)
settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
settings.FRAME_DIR.mkdir(parents=True, exist_ok=True)
settings.EXPORTS_DIR.mkdir(parents=True, exist_ok=True)

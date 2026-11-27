import os
import cv2
import uuid
import math
import numpy as np
from pathlib import Path
from typing import Dict, Any, Optional, Tuple
from fastapi import UploadFile
from app.core.config import settings
from app.core.logging import logger

class VideoService:
    @staticmethod
    def extract_metadata(video_path: str) -> Dict[str, Any]:
        """
        Extracts video metadata using OpenCV.
        """
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise ValueError(f"Unable to open video file at {video_path}")

        fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 0
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)) or 1280
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)) or 720
        duration_sec = (frame_count / fps) if fps > 0 else 0.0

        cap.release()

        return {
            "fps": round(float(fps), 2),
            "frame_count": frame_count,
            "width": width,
            "height": height,
            "duration_sec": round(float(duration_sec), 2)
        }

    @staticmethod
    async def save_upload(file: UploadFile) -> Tuple[str, str, Dict[str, Any]]:
        """
        Saves uploaded file to disk and extracts video properties.
        """
        ext = Path(file.filename or "").suffix.lower()
        if ext not in settings.ALLOWED_EXTENSIONS:
            raise ValueError(f"Unsupported file format '{ext}'. Allowed: {', '.join(settings.ALLOWED_EXTENSIONS)}")

        file_id = str(uuid.uuid4())
        stored_filename = f"{file_id}{ext}"
        destination = settings.UPLOAD_DIR / stored_filename

        # Write uploaded chunks to disk
        content = await file.read()
        if len(content) > settings.MAX_FILE_SIZE_MB * 1024 * 1024:
            raise ValueError(f"File exceeds maximum upload size of {settings.MAX_FILE_SIZE_MB}MB")

        with open(destination, "wb") as f:
            f.write(content)

        metadata = VideoService.extract_metadata(str(destination))
        return file_id, stored_filename, metadata

    @staticmethod
    def extract_frame(video_path: str, frame_idx: int) -> Optional[np.ndarray]:
        """
        Extracts a single decoded video frame at frame_idx.
        """
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            return None

        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
        ret, frame = cap.read()
        cap.release()

        if ret and frame is not None:
            return frame
        return None

    @staticmethod
    def save_frame_jpeg(frame_bgr: np.ndarray, out_path: Path) -> bool:
        """
        Saves a BGR frame as JPEG to the specified path.
        """
        try:
            out_path.parent.mkdir(parents=True, exist_ok=True)
            cv2.imwrite(str(out_path), frame_bgr, [cv2.IMWRITE_JPEG_QUALITY, 85])
            return True
        except Exception as e:
            logger.error(f"Failed to save frame JPEG: {e}")
            return False

    @staticmethod
    def generate_demo_match_video() -> Optional[str]:
        """
        Generates a synthetic high-fidelity broadcast football clip (60 frames @ 25fps = 2.4s)
        featuring a realistic stadium pitch with grass stripe texture, penalty area lines,
        an attacking team in white/lime jerseys, a defending line in red/dark jerseys,
        a goalkeeper, and a through-ball pass illustrating a controversial tight offside situation.
        """
        demo_filename = "demo_football_var_incident.mp4"
        demo_path = settings.UPLOAD_DIR / demo_filename
        if demo_path.exists():
            return str(demo_path)

        logger.info("Generating realistic synthetic football broadcast clip for RefVision AI demo...")
        w, h = 1280, 720
        fps = 25.0
        n_frames = 90  # 3.6 seconds

        # Use mp4v codec
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(str(demo_path), fourcc, fps, (w, h))

        if not out.isOpened():
            logger.error("Failed to initialize VideoWriter for demo video.")
            return None

        for f_idx in range(n_frames):
            # Create base pitch with subtle grass stripes
            frame = np.zeros((h, w, 3), dtype=np.uint8)
            # Stadium pitch green gradient
            for y in range(h):
                stripe = ((y // 45) % 2 == 0)
                base_g = 75 if stripe else 62
                base_r = 15
                base_b = 20
                frame[y, :] = [base_b, base_g, base_r]

            # Perspective pitch lines (penalty area, goal line, touchline)
            # Goal line at right
            cv2.line(frame, (1150, 40), (1050, 680), (220, 240, 220), 4)
            # Penalty box line
            cv2.line(frame, (860, 110), (740, 630), (220, 240, 220), 3)
            # Penalty area top line
            cv2.line(frame, (860, 110), (1125, 80), (220, 240, 220), 3)
            # Penalty area bottom line
            cv2.line(frame, (740, 630), (1060, 640), (220, 240, 220), 3)
            # Center circle arc / penalty arc
            cv2.ellipse(frame, (740, 370), (90, 140), 0, 90, 270, (200, 230, 200), 2)

            # Pass event happens at frame 35
            # Attacking midfielder at (380, 420) playing through-ball forward
            # Attacking striker sprinting towards goal (X: 720 -> 840)
            # Defending line:
            # Goalkeeper at (1070, 360)
            # Last outfield defender (sweeper/CB2) at (790, 480)
            # Second-last defender (CB1) at (775 + f_idx*0.4, 280)
            # Attacker striker at (750 + f_idx*1.2, 330)

            # Defender 1 (Goalkeeper): Yellow jersey
            gk_x, gk_y = 1060, 360 + int(math.sin(f_idx * 0.1) * 8)
            cv2.rectangle(frame, (gk_x - 14, gk_y - 32), (gk_x + 14, gk_y + 32), (40, 220, 240), -1)  # Yellow
            cv2.circle(frame, (gk_x, gk_y - 40), 10, (180, 200, 220), -1)  # Head

            # Defender 2 (Deep CB): Red jersey
            d2_x, d2_y = int(820 + f_idx * 0.2), 480
            cv2.rectangle(frame, (d2_x - 14, d2_y - 30), (d2_x + 14, d2_y + 30), (40, 40, 220), -1)  # Red
            cv2.circle(frame, (d2_x, d2_y - 38), 10, (180, 200, 220), -1)

            # Defender 3 (Second-last opponent CB1 - defines offside line!): Red jersey
            d3_x, d3_y = int(770 + f_idx * 0.35), 280
            cv2.rectangle(frame, (d3_x - 14, d3_y - 30), (d3_x + 14, d3_y + 30), (40, 40, 220), -1)
            cv2.circle(frame, (d3_x, d3_y - 38), 10, (180, 200, 220), -1)

            # Defender 4 (Full-back): Red jersey
            d4_x, d4_y = int(750 + f_idx * 0.2), 160
            cv2.rectangle(frame, (d4_x - 14, d4_y - 30), (d4_x + 14, d4_y + 30), (40, 40, 220), -1)
            cv2.circle(frame, (d4_x, d4_y - 38), 10, (180, 200, 220), -1)

            # Attacker 1 (Passer/Midfielder): White/Cyan jersey
            p1_x, p1_y = 360 + int(f_idx * 0.4), 410
            cv2.rectangle(frame, (p1_x - 14, p1_y - 30), (p1_x + 14, p1_y + 30), (240, 240, 240), -1)  # White
            cv2.circle(frame, (p1_x, p1_y - 38), 10, (180, 200, 220), -1)

            # Attacker 2 (Striker making the run): White/Cyan jersey
            # Starts behind line, crosses around frame 35-37!
            a2_x = int(730 + f_idx * 1.35)
            a2_y = 325
            cv2.rectangle(frame, (a2_x - 14, a2_y - 30), (a2_x + 14, a2_y + 30), (240, 240, 240), -1)
            cv2.circle(frame, (a2_x, a2_y - 38), 10, (180, 200, 220), -1)

            # Ball trajectory
            # Before frame 35: near passer feet (p1_x + 12, p1_y + 20)
            # Frame 35+: released through ball towards (a2_x + 120, a2_y)
            if f_idx < 35:
                ball_x = p1_x + 12
                ball_y = p1_y + 22
            else:
                progress = (f_idx - 35) / 55.0
                ball_x = int((p1_x + 12) + progress * 520)
                ball_y = int((p1_y + 22) + progress * -60)

            # Draw ball with motion shadow
            cv2.circle(frame, (ball_x, ball_y), 7, (255, 255, 255), -1)
            cv2.circle(frame, (ball_x, ball_y), 7, (20, 20, 20), 1)

            out.write(frame)

        out.release()
        logger.info(f"Generated demo match video at: {demo_path}")
        return str(demo_path)

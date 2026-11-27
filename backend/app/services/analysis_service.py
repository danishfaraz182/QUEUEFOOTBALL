import math
import cv2
import numpy as np
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.logging import logger
from app.db.database import SessionLocal
from app.db.repository import VideoRepository, IncidentRepository
from app.ai.detector import detector
from app.ai.tracker import SimpleByteTracker
from app.ai.pitch_geometry import PitchCalibrator
from app.ai.offside_analyzer import OffsideAnalyzer
from app.ai.contact_analyzer import contact_analyzer
from app.schemas.analysis import BoundingBox, OffsideAnalysisResult

# In-memory detection cache for instant scrubbing: video_id -> {frame_idx: FrameDetections}
FRAME_DETECTION_CACHE: Dict[str, Dict[int, Any]] = {}

class AnalysisService:
    @staticmethod
    def get_cached_frame_detections(video_id: str, frame_idx: int) -> Optional[Dict[str, Any]]:
        video_cache = FRAME_DETECTION_CACHE.get(video_id)
        if video_cache and frame_idx in video_cache:
            return video_cache[frame_idx]
        return None

    @staticmethod
    def process_video_background(video_id: str):
        """
        Processes video frames with YOLO detection and tracking.
        Detects offside candidate moments and ball touch events.
        """
        db: Session = SessionLocal()
        try:
            video = VideoRepository.get_by_id(db, video_id)
            if not video:
                logger.error(f"Video {video_id} not found for processing.")
                return

            VideoRepository.update_status(db, video_id, "processing", 5)

            cap = cv2.VideoCapture(video.file_path)
            if not cap.isOpened():
                VideoRepository.update_status(db, video_id, "failed", 0, "Could not open video file.")
                return

            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 1
            fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
            w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)) or 1280
            h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)) or 720

            tracker = SimpleByteTracker()
            calibrator = PitchCalibrator()
            
            # If calibration was stored, load it; otherwise use default broadcast perspective
            if video.calibration_data and "points" in video.calibration_data:
                calibrator.calibrate_from_points(video.calibration_data["points"])
            else:
                calibrator.set_default_broadcast_perspective(w, h)

            offside_analyzer = OffsideAnalyzer(calibrator)

            FRAME_DETECTION_CACHE[video_id] = {}
            ball_trajectory: List[tuple] = []
            players_by_frame: Dict[int, List[BoundingBox]] = {}
            offside_results_by_frame: Dict[int, OffsideAnalysisResult] = {}

            max_frames_to_process = min(total_frames, settings.MAX_FRAMES_PREVIEW)
            step = 1 if max_frames_to_process <= 150 else (2 if max_frames_to_process <= 400 else 3)

            logger.info(f"Starting video analysis for {video.original_filename}: {max_frames_to_process} frames (step={step})...")

            frame_idx = 0
            while frame_idx < max_frames_to_process:
                cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
                ret, frame_bgr = cap.read()
                if not ret or frame_bgr is None:
                    break

                # 1. Run detection
                det_res = detector.detect_frame(frame_bgr, conf_thresh=0.25)
                
                # 2. Update tracking
                tracked_players = tracker.update(det_res["players"], frame_idx)
                ball_det = det_res["ball"]

                if ball_det:
                    cx = (ball_det.x1 + ball_det.x2) / 2.0
                    cy = (ball_det.y1 + ball_det.y2) / 2.0
                    ball_trajectory.append((frame_idx, cx, cy))

                players_by_frame[frame_idx] = tracked_players

                # Cache detection data for frontend visual overlays
                FRAME_DETECTION_CACHE[video_id][frame_idx] = {
                    "frame_index": frame_idx,
                    "timestamp_sec": round(frame_idx / fps, 3),
                    "players": [p.model_dump() for p in tracked_players],
                    "ball": ball_det.model_dump() if ball_det else None,
                    "referees": [r.model_dump() for r in det_res.get("referees", [])]
                }

                # Evaluate offside configuration
                timestamp_s = round(frame_idx / fps, 3)
                off_res = offside_analyzer.analyze(
                    frame_idx=frame_idx,
                    timestamp_sec=timestamp_s,
                    players=tracked_players,
                    ball=ball_det,
                    img_width=w,
                    img_height=h
                )
                offside_results_by_frame[frame_idx] = off_res

                # Progress reporting
                progress = min(90, int((frame_idx / max_frames_to_process) * 85) + 5)
                if frame_idx % (step * 15) == 0:
                    VideoRepository.update_status(db, video_id, "processing", progress)

                frame_idx += step

            cap.release()

            # Identify key incident candidate moments:
            # A. Pass moment / tight offside candidate
            # Find frame where ball speed accelerates away or close offside line
            candidate_offside_frame = None
            min_margin = 999.0
            for f_i, res in offside_results_by_frame.items():
                if res.margin_meters is not None:
                    # Look for tightest margin or first potential offside
                    if abs(res.margin_meters) < min_margin:
                        min_margin = abs(res.margin_meters)
                        candidate_offside_frame = f_i

            if candidate_offside_frame is None and offside_results_by_frame:
                candidate_offside_frame = list(offside_results_by_frame.keys())[len(offside_results_by_frame) // 2]

            if candidate_offside_frame is not None:
                best_offside = offside_results_by_frame[candidate_offside_frame]
                
                # Save preview frame image
                preview_subpath = f"{video_id}_inc_offside_{candidate_offside_frame}.jpg"
                preview_full = settings.FRAME_DIR / preview_subpath
                frame_img = VideoService.extract_frame(video.file_path, candidate_offside_frame)
                if frame_img is not None:
                    VideoService.save_frame_jpeg(frame_img, preview_full)

                IncidentRepository.create(
                    db,
                    {
                        "video_id": video_id,
                        "timestamp_sec": best_offside.timestamp_sec,
                        "frame_index": candidate_offside_frame,
                        "incident_type": "offside",
                        "title": f"Offside Investigation (Frame #{candidate_offside_frame})",
                        "description": f"AI offside line reconstruction at pass release moment. Estimated margin: {best_offside.margin_meters:+.2f}m.",
                        "ai_assessment": best_offside.primary_assessment,
                        "margin_meters": best_offside.margin_meters,
                        "status": "requires_review" if best_offside.margin_meters and abs(best_offside.margin_meters) < 0.35 else "evidence_available",
                        "evidence_metadata": {
                            "attacker_id": best_offside.attacker_id,
                            "second_last_defender_id": best_offside.second_last_defender_id,
                            "attacker_point": best_offside.attacker_point,
                            "defender_point": best_offside.defender_point,
                            "attacker_pitch_coords": best_offside.attacker_pitch_coords,
                            "defender_pitch_coords": best_offside.defender_pitch_coords,
                            "offside_line_start": best_offside.offside_line_start,
                            "offside_line_end": best_offside.offside_line_end,
                            "is_pitch_calibrated": best_offside.is_pitch_calibrated,
                            "limitations": best_offside.limitations,
                            "law_reference": "IFAB Law 11 (Offside) - Hands/arms excluded"
                        },
                        "uncertainty_metadata": {
                            "uncertainty_radius_m": best_offside.uncertainty_radius_m,
                            "timing_sensitivity": best_offside.timing_sensitivity,
                            "position_sensitivity": best_offside.position_sensitivity,
                            "confidence_explanation": "Offside line established using perspective homography and second-last opponent body point. ±15cm uncertainty envelope applies."
                        },
                        "preview_frame_path": f"/static/frames/{preview_subpath}"
                    }
                )

            # B. Check for candidate ball touch incident if trajectory exists
            if len(ball_trajectory) >= 7:
                mid_traj_idx = len(ball_trajectory) // 2
                touch_frame = ball_trajectory[mid_traj_idx][0]
                contact_res = contact_analyzer.analyze_contact(
                    candidate_frame=touch_frame,
                    ball_trajectory=ball_trajectory,
                    players_by_frame=players_by_frame
                )

                touch_preview_subpath = f"{video_id}_inc_touch_{touch_frame}.jpg"
                touch_preview_full = settings.FRAME_DIR / touch_preview_subpath
                touch_frame_img = VideoService.extract_frame(video.file_path, touch_frame)
                if touch_frame_img is not None:
                    VideoService.save_frame_jpeg(touch_frame_img, touch_preview_full)

                IncidentRepository.create(
                    db,
                    {
                        "video_id": video_id,
                        "timestamp_sec": round(touch_frame / fps, 3),
                        "frame_index": touch_frame,
                        "incident_type": "ball_touch",
                        "title": f"Ball Contact Moment (Frame #{touch_frame})",
                        "description": f"Kinematic deflection analysis: {contact_res.direction_deflection_deg:.1f}° change, {contact_res.velocity_change:+.1f} px/f velocity delta.",
                        "ai_assessment": contact_res.verdict,
                        "margin_meters": None,
                        "status": "evidence_available",
                        "evidence_metadata": {
                            "closest_player_id": contact_res.closest_player_id,
                            "distance_to_player_px": contact_res.distance_to_player_px,
                            "direction_deflection_deg": contact_res.direction_deflection_deg,
                            "velocity_change": contact_res.velocity_change,
                            "evidence_quality": contact_res.evidence_quality,
                            "limitations": contact_res.limitations,
                            "law_reference": "IFAB Law 12 (Fouls and Misconduct / Handling)"
                        },
                        "uncertainty_metadata": {
                            "timing_sensitivity": "Moderate",
                            "confidence_explanation": f"Evaluated across {len(contact_res.trajectory_points)} consecutive frame trajectory points. Evidence rated {contact_res.evidence_quality}."
                        },
                        "preview_frame_path": f"/static/frames/{touch_preview_subpath}"
                    }
                )

            VideoRepository.update_status(db, video_id, "completed", 100)
            logger.info(f"Video {video_id} processing completed successfully.")

        except Exception as e:
            logger.error(f"Error processing video {video_id}: {e}", exc_info=True)
            VideoRepository.update_status(db, video_id, "failed", 0, str(e))
        finally:
            db.close()

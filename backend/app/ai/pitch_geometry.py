import cv2
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from app.core.config import settings
from app.core.logging import logger

class PitchCalibrator:
    """
    Handles camera perspective calibration and metric 2D pitch plane transformations.
    Standard pitch dimensions: 105m length x 68m width.
    """
    def __init__(self, pitch_length: float = 105.0, pitch_width: float = 68.0):
        self.pitch_length = pitch_length
        self.pitch_width = pitch_width
        self.H_img2pitch: Optional[np.ndarray] = None
        self.H_pitch2img: Optional[np.ndarray] = None
        self.is_calibrated: bool = False
        self.calibration_points: List[Dict[str, Any]] = []

    def calibrate_from_points(self, points: List[Dict[str, Any]]) -> bool:
        """
        Calculates 3x3 homography matrix from at least 4 corresponding (image_x, image_y) <-> (pitch_x, pitch_y) points.
        """
        if len(points) < 4:
            logger.warning("Pitch calibration requires at least 4 points.")
            self.is_calibrated = False
            return False

        src_pts = np.array([[p["image_x"], p["image_y"]] for p in points], dtype=np.float32)
        dst_pts = np.array([[p["pitch_x"], p["pitch_y"]] for p in points], dtype=np.float32)

        try:
            H, status = cv2.findHomography(src_pts, dst_pts, cv2.RANSAC, 5.0)
            if H is not None and np.linalg.matrix_rank(H) == 3:
                self.H_img2pitch = H
                self.H_pitch2img = np.linalg.inv(H)
                self.is_calibrated = True
                self.calibration_points = points
                logger.info("Pitch homography calibrated successfully.")
                return True
            else:
                logger.warning("Homography calculation failed: degenerate configuration.")
                self.is_calibrated = False
                return False
        except Exception as e:
            logger.error(f"Error computing pitch homography: {e}")
            self.is_calibrated = False
            return False

    def set_default_broadcast_perspective(self, img_w: int, img_h: int, attack_direction: str = "right"):
        """
        Sets a default realistic broadcast camera homography for tactical broadcast footage
        centered on the penalty box / final third of the pitch.
        """
        # 4 standard pitch landmarks for attacking the right goal (X=105)
        # Landmark 1: Penalty box top corner (X = 88.5, Y = 13.84)
        # Landmark 2: Penalty box bottom corner (X = 88.5, Y = 54.16)
        # Landmark 3: Goal line top corner (X = 105.0, Y = 0.0)
        # Landmark 4: Goal line bottom corner (X = 105.0, Y = 68.0)
        landmarks = [
            {"image_x": img_w * 0.28, "image_y": img_h * 0.28, "pitch_x": 80.0, "pitch_y": 10.0, "name": "Deep Third Top"},
            {"image_x": img_w * 0.18, "image_y": img_h * 0.88, "pitch_x": 80.0, "pitch_y": 60.0, "name": "Deep Third Bottom"},
            {"image_x": img_w * 0.88, "image_y": img_h * 0.22, "pitch_x": 105.0, "pitch_y": 10.0, "name": "Goal Line Top"},
            {"image_x": img_w * 0.82, "image_y": img_h * 0.82, "pitch_x": 105.0, "pitch_y": 60.0, "name": "Goal Line Bottom"},
        ]
        self.calibrate_from_points(landmarks)

    def image_to_pitch(self, u: float, v: float) -> Optional[Tuple[float, float]]:
        """
        Maps image coordinates (u, v) to metric pitch plane coordinates (X, Y) in meters.
        """
        if not self.is_calibrated or self.H_img2pitch is None:
            return None

        pt = np.array([[[u, v]]], dtype=np.float32)
        dst = cv2.perspectiveTransform(pt, self.H_img2pitch)
        x_m = float(dst[0][0][0])
        y_m = float(dst[0][0][1])
        return (x_m, y_m)

    def pitch_to_image(self, X: float, Y: float) -> Optional[Tuple[float, float]]:
        """
        Maps pitch plane coordinates (X, Y) in meters to image plane coordinates (u, v).
        """
        if not self.is_calibrated or self.H_pitch2img is None:
            return None

        pt = np.array([[[X, Y]]], dtype=np.float32)
        dst = cv2.perspectiveTransform(pt, self.H_pitch2img)
        u = float(dst[0][0][0])
        v = float(dst[0][0][1])
        return (u, v)

    def get_offside_line_image_coords(
        self,
        defender_pitch_x: float,
        img_w: int,
        img_h: int
    ) -> Tuple[Optional[Tuple[float, float]], Optional[Tuple[float, float]]]:
        """
        Generates the true perspective offside line on the image plane.
        On the pitch plane, the offside line is X = defender_pitch_x, stretching across width Y from 0 to 68m.
        We project these endpoints to image space.
        """
        if self.is_calibrated and self.H_pitch2img is not None:
            # Top of pitch (Y = 0)
            pt_top = self.pitch_to_image(defender_pitch_x, 0.0)
            # Bottom of pitch (Y = self.pitch_width)
            pt_bottom = self.pitch_to_image(defender_pitch_x, self.pitch_width)
            if pt_top and pt_bottom:
                return (pt_top, pt_bottom)

        return (None, None)

    def calculate_pitch_distance(self, pt1_img: Tuple[float, float], pt2_img: Tuple[float, float]) -> Optional[float]:
        """
        Calculates ground-plane Euclidean distance in meters between two image points.
        """
        p1_pitch = self.image_to_pitch(pt1_img[0], pt1_img[1])
        p2_pitch = self.image_to_pitch(pt2_img[0], pt2_img[1])
        if p1_pitch and p2_pitch:
            dx = p1_pitch[0] - p2_pitch[0]
            dy = p1_pitch[1] - p2_pitch[1]
            return float(np.sqrt(dx * dx + dy * dy))
        return None

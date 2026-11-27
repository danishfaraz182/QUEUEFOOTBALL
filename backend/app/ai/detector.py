import cv2
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from ultralytics import YOLO
from app.core.config import settings
from app.core.logging import logger
from app.schemas.analysis import BoundingBox

class FootballDetector:
    def __init__(self, model_path: str = settings.YOLO_MODEL_PATH):
        self.model_path = model_path
        self.model: Optional[YOLO] = None
        self._load_model()

    def _load_model(self):
        try:
            logger.info(f"Loading YOLO model from {self.model_path}...")
            self.model = YOLO(self.model_path)
            logger.info("YOLO model loaded successfully.")
        except Exception as e:
            logger.error(f"Failed to load YOLO model: {e}")
            self.model = None

    def detect_frame(self, frame_bgr: np.ndarray, conf_thresh: float = 0.30) -> Dict[str, Any]:
        """
        Runs object detection on a single BGR video frame.
        Extracts persons (players/referees) and sports balls.
        Performs color clustering on player upper body to identify team.
        """
        if self.model is None or frame_bgr is None:
            return {"players": [], "ball": None, "referees": []}

        h, w, _ = frame_bgr.shape
        results = self.model.predict(
            source=frame_bgr,
            conf=conf_thresh,
            classes=[0, 32],  # 0: person, 32: sports ball in COCO
            verbose=False
        )

        players: List[BoundingBox] = []
        balls: List[BoundingBox] = []
        referees: List[BoundingBox] = []

        if not results or len(results) == 0:
            return {"players": [], "ball": None, "referees": []}

        boxes = results[0].boxes
        if boxes is None or len(boxes) == 0:
            return {"players": [], "ball": None, "referees": []}

        # Extract all detected objects
        raw_persons = []
        for box in boxes:
            cls_id = int(box.cls[0].item())
            conf = float(box.conf[0].item())
            coords = box.xyxy[0].tolist()
            x1, y1, x2, y2 = max(0, coords[0]), max(0, coords[1]), min(w, coords[2]), min(h, coords[3])

            if cls_id == 32:  # Sports ball
                balls.append(
                    BoundingBox(
                        x1=x1, y1=y1, x2=x2, y2=y2,
                        confidence=conf,
                        class_id=32,
                        class_name="sports ball"
                    )
                )
            elif cls_id == 0:  # Person
                # Filter out absurdly small noise detections
                box_h = y2 - y1
                box_w = x2 - x1
                if box_h > 20 and box_w > 10:
                    raw_persons.append({
                        "x1": x1, "y1": y1, "x2": x2, "y2": y2,
                        "conf": conf, "cls_id": 0
                    })

        # Process team classification based on jersey color for detected persons
        if raw_persons:
            classified_persons = self._classify_teams(frame_bgr, raw_persons)
            for p in classified_persons:
                bbox = BoundingBox(
                    x1=p["x1"], y1=p["y1"], x2=p["x2"], y2=p["y2"],
                    confidence=p["conf"],
                    class_id=0,
                    class_name="person",
                    team=p["team"],
                    color_rgb=p["color_rgb"]
                )
                if p["team"] == "referee":
                    referees.append(bbox)
                else:
                    players.append(bbox)

        # Select highest confidence ball detection
        primary_ball = max(balls, key=lambda b: b.confidence) if balls else None

        return {
            "players": players,
            "ball": primary_ball,
            "referees": referees
        }

    def _classify_teams(self, frame_bgr: np.ndarray, persons: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Samples dominant jersey color from upper torso of each player.
        Clusters into Team A (Attacking), Team B (Defending), Referee, or Goalkeeper.
        """
        h_img, w_img, _ = frame_bgr.shape
        colors = []
        
        for p in persons:
            x1, y1, x2, y2 = int(p["x1"]), int(p["y1"]), int(p["x2"]), int(p["y2"])
            box_h = y2 - y1
            box_w = x2 - x1
            
            # Sample upper torso: top 20% to 50% of the bounding box height, inner 60% of width
            torso_y1 = min(h_img - 1, max(0, y1 + int(box_h * 0.20)))
            torso_y2 = min(h_img - 1, max(0, y1 + int(box_h * 0.50)))
            torso_x1 = min(w_img - 1, max(0, x1 + int(box_w * 0.20)))
            torso_x2 = min(w_img - 1, max(0, x2 - int(box_w * 0.20)))
            
            if torso_y2 > torso_y1 and torso_x2 > torso_x1:
                torso_crop = frame_bgr[torso_y1:torso_y2, torso_x1:torso_x2]
                avg_bgr = np.mean(torso_crop, axis=(0, 1))
                # Convert BGR to RGB
                avg_rgb = [int(avg_bgr[2]), int(avg_bgr[1]), int(avg_bgr[0])]
            else:
                avg_rgb = [128, 128, 128]
            
            p["color_rgb"] = avg_rgb
            colors.append(avg_rgb)

        if len(colors) < 2:
            for p in persons:
                p["team"] = "attacking"
            return persons

        # Simple luminosity / color clustering
        color_arr = np.array(colors, dtype=np.float32)
        # Check referee colors (high yellow/lime/black) vs field teams
        # Use k-means with k=2 on colors to split primary teams
        try:
            from sklearn.cluster import KMeans
            k = min(3 if len(colors) >= 6 else 2, len(colors))
            kmeans = KMeans(n_clusters=k, random_state=42, n_init=10).fit(color_arr)
            labels = kmeans.labels_

            # Determine which cluster is attacking vs defending
            # Default convention: Cluster 0 = attacking (light or Team 1), Cluster 1 = defending (dark or Team 2)
            for idx, p in enumerate(persons):
                cluster = labels[idx]
                if cluster == 0:
                    p["team"] = "attacking"
                elif cluster == 1:
                    p["team"] = "defending"
                else:
                    # Could be referee or goalkeeper
                    rgb = p["color_rgb"]
                    # If high brightness and saturated yellow/black
                    if (rgb[0] > 180 and rgb[1] > 180 and rgb[2] < 100) or (rgb[0] < 50 and rgb[1] < 50 and rgb[2] < 50):
                        p["team"] = "referee"
                    else:
                        p["team"] = "defending"
        except Exception:
            # Fallback simple split based on brightness
            for p in persons:
                rgb = p["color_rgb"]
                brightness = 0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]
                p["team"] = "attacking" if brightness > 120 else "defending"

        return persons

detector = FootballDetector()

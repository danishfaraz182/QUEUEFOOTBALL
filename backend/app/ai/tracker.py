import numpy as np
from typing import List, Dict, Any, Optional
from app.schemas.analysis import BoundingBox

class TrackedObject:
    def __init__(self, track_id: int, bbox: BoundingBox, frame_idx: int):
        self.track_id = track_id
        self.bbox = bbox
        self.start_frame = frame_idx
        self.last_frame = frame_idx
        self.missed_frames = 0
        # History of centroid positions: [(frame_idx, cx, cy)]
        cx = (bbox.x1 + bbox.x2) / 2.0
        cy = (bbox.y1 + bbox.y2) / 2.0
        self.history = [(frame_idx, cx, cy)]
        self.velocity = [0.0, 0.0]  # (vx, vy) in pixels/frame

    def update(self, bbox: BoundingBox, frame_idx: int):
        self.bbox = bbox
        self.last_frame = frame_idx
        self.missed_frames = 0
        
        cx = (bbox.x1 + bbox.x2) / 2.0
        cy = (bbox.y1 + bbox.y2) / 2.0
        
        if len(self.history) > 0:
            prev_frame, prev_cx, prev_cy = self.history[-1]
            dt = max(1, frame_idx - prev_frame)
            self.velocity = [(cx - prev_cx) / dt, (cy - prev_cy) / dt]
            
        self.history.append((frame_idx, cx, cy))
        if len(self.history) > 60:
            self.history.pop(0)

class SimpleByteTracker:
    """
    Multi-object tracker associating detections across frames using IoU & Centroid Euclidean distance.
    Preserves player identities and team labels.
    """
    def __init__(self, max_missed_frames: int = 15, iou_thresh: float = 0.25):
        self.max_missed_frames = max_missed_frames
        self.iou_thresh = iou_thresh
        self.tracks: Dict[int, TrackedObject] = {}
        self.next_track_id = 1

    def _compute_iou(self, b1: BoundingBox, b2: BoundingBox) -> float:
        x1 = max(b1.x1, b2.x1)
        y1 = max(b1.y1, b2.y1)
        x2 = min(b1.x2, b2.x2)
        y2 = min(b1.y2, b2.y2)

        intersection = max(0.0, x2 - x1) * max(0.0, y2 - y1)
        area1 = (b1.x2 - b1.x1) * (b1.y2 - b1.y1)
        area2 = (b2.x2 - b2.x1) * (b2.y2 - b2.y1)
        union = area1 + area2 - intersection

        return intersection / union if union > 0 else 0.0

    def _centroid_dist(self, b1: BoundingBox, b2: BoundingBox) -> float:
        c1x = (b1.x1 + b1.x2) / 2.0
        c1y = (b1.y1 + b1.y2) / 2.0
        c2x = (b2.x1 + b2.x2) / 2.0
        c2y = (b2.y1 + b2.y2) / 2.0
        return float(np.sqrt((c1x - c2x) ** 2 + (c1y - c2y) ** 2))

    def update(self, detections: List[BoundingBox], frame_idx: int) -> List[BoundingBox]:
        active_track_ids = list(self.tracks.keys())
        updated_tracks = set()
        assigned_detections = set()

        if active_track_ids and detections:
            # Build cost matrix based on IoU and centroid distance
            cost_matrix = []
            for tid in active_track_ids:
                row = []
                for det in detections:
                    iou = self._compute_iou(self.tracks[tid].bbox, det)
                    dist = self._centroid_dist(self.tracks[tid].bbox, det)
                    # Score: Higher IoU and lower distance is better
                    score = iou - (dist / 1000.0)
                    row.append(score)
                cost_matrix.append(row)

            # Greedy matching
            matches = []
            flat_scores = []
            for r_idx, row in enumerate(cost_matrix):
                for c_idx, score in enumerate(row):
                    flat_scores.append((score, r_idx, c_idx))

            flat_scores.sort(key=lambda x: x[0], reverse=True)
            matched_r = set()
            matched_c = set()

            for score, r_idx, c_idx in flat_scores:
                if r_idx not in matched_r and c_idx not in matched_c:
                    # Check matching criteria
                    b1 = self.tracks[active_track_ids[r_idx]].bbox
                    b2 = detections[c_idx]
                    iou = self._compute_iou(b1, b2)
                    dist = self._centroid_dist(b1, b2)

                    if iou >= self.iou_thresh or dist < 80:
                        matched_r.add(r_idx)
                        matched_c.add(c_idx)
                        matches.append((active_track_ids[r_idx], c_idx))

            for tid, det_idx in matches:
                det = detections[det_idx]
                det.track_id = tid
                # Inherit or smooth team
                if not det.team and self.tracks[tid].bbox.team:
                    det.team = self.tracks[tid].bbox.team
                self.tracks[tid].update(det, frame_idx)
                updated_tracks.add(tid)
                assigned_detections.add(det_idx)

        # Create new tracks for unassigned detections
        for idx, det in enumerate(detections):
            if idx not in assigned_detections:
                tid = self.next_track_id
                self.next_track_id += 1
                det.track_id = tid
                self.tracks[tid] = TrackedObject(tid, det, frame_idx)
                updated_tracks.add(tid)

        # Mark missed frames for tracks not seen
        to_delete = []
        for tid, track in self.tracks.items():
            if tid not in updated_tracks:
                track.missed_frames += 1
                if track.missed_frames > self.max_missed_frames:
                    to_delete.append(tid)

        for tid in to_delete:
            del self.tracks[tid]

        return detections

    def get_trajectory(self, track_id: int) -> List[Tuple]:
        if track_id in self.tracks:
            return self.tracks[track_id].history
        return []

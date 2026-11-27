import math
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from app.schemas.analysis import BoundingBox, BallContactResult

class BallContactAnalyzer:
    """
    Analyzes suspected ball contact moments (kicks, deflections, potential handballs)
    by measuring ball trajectory continuity, angular deflection, speed change,
    and proximity to player extremities across consecutive frames.
    """
    def analyze_contact(
        self,
        candidate_frame: int,
        ball_trajectory: List[Tuple[int, float, float]],  # List of (frame_idx, cx, cy)
        players_by_frame: Dict[int, List[BoundingBox]],
        window_size: int = 7
    ) -> BallContactResult:
        limitations: List[str] = []
        half_win = window_size // 2
        start_frame = candidate_frame - half_win
        end_frame = candidate_frame + half_win

        # Filter trajectory points in the window
        pts_in_window = [pt for pt in ball_trajectory if start_frame <= pt[0] <= end_frame]
        pts_map = {pt[0]: (pt[1], pt[2]) for pt in pts_in_window}

        # Check detection continuity
        expected_frames = range(start_frame, end_frame + 1)
        missing_count = sum(1 for f in expected_frames if f not in pts_map)

        if len(pts_in_window) < 3 or candidate_frame not in pts_map:
            return BallContactResult(
                candidate_frame=candidate_frame,
                verdict="Insufficient visual evidence",
                velocity_change=0.0,
                direction_deflection_deg=0.0,
                closest_player_id=None,
                distance_to_player_px=999.0,
                trajectory_points=[{"frame": pt[0], "x": pt[1], "y": pt[2]} for pt in pts_in_window],
                evidence_quality="Poor",
                limitations=["Ball detection intermittent or lost in consecutive frames due to motion blur, occlusion, or low resolution."]
            )

        if missing_count > 2:
            limitations.append(f"Intermittent tracking: {missing_count} frames missing in the ±{half_win} frame window.")

        # Compute pre-contact and post-contact motion vectors
        pre_pts = [pts_map[f] for f in range(start_frame, candidate_frame) if f in pts_map]
        post_pts = [pts_map[f] for f in range(candidate_frame + 1, end_frame + 1) if f in pts_map]

        if not pre_pts or not post_pts:
            return BallContactResult(
                candidate_frame=candidate_frame,
                verdict="Insufficient visual evidence",
                velocity_change=0.0,
                direction_deflection_deg=0.0,
                closest_player_id=None,
                distance_to_player_px=999.0,
                trajectory_points=[{"frame": pt[0], "x": pt[1], "y": pt[2]} for pt in pts_in_window],
                evidence_quality="Low",
                limitations=["Insufficient continuous frames before or after the suspected contact moment."]
            )

        # Average pre-contact velocity
        cand_pt = pts_map[candidate_frame]
        vx_pre = cand_pt[0] - pre_pts[-1][0]
        vy_pre = cand_pt[1] - pre_pts[-1][1]
        speed_pre = math.sqrt(vx_pre * vx_pre + vy_pre * vy_pre)

        # Average post-contact velocity
        vx_post = post_pts[0][0] - cand_pt[0]
        vy_post = post_pts[0][1] - cand_pt[1]
        speed_post = math.sqrt(vx_post * vx_post + vy_post * vy_post)

        # Angular deflection in degrees
        dot = (vx_pre * vx_post) + (vy_pre * vy_post)
        mag_mult = max(1e-5, speed_pre * speed_post)
        cos_theta = max(-1.0, min(1.0, dot / mag_mult))
        deflection_deg = math.degrees(math.acos(cos_theta))

        # Speed delta
        speed_delta = round(speed_post - speed_pre, 2)

        # Find closest player to ball at candidate frame
        cand_players = players_by_frame.get(candidate_frame, [])
        closest_player_id = None
        min_dist = 999.0

        for p in cand_players:
            # Distance from ball center to player box
            cx_box = (p.x1 + p.x2) / 2.0
            cy_box = (p.y1 + p.y2) / 2.0
            
            # Distance to nearest box edge / boot region (bottom of box)
            closest_x = max(p.x1, min(cand_pt[0], p.x2))
            closest_y = max(p.y1, min(cand_pt[1], p.y2))
            dist = math.sqrt((cand_pt[0] - closest_x) ** 2 + (cand_pt[1] - closest_y) ** 2)
            
            if dist < min_dist:
                min_dist = dist
                closest_player_id = p.track_id

        # Determine evidence verdict grounded in physical continuity
        # Trajectory changes can also occur from ball spin or pitch bounce
        if min_dist < 45.0 and (deflection_deg > 35.0 or abs(speed_delta) > 15.0):
            verdict = "Visible contact evidence"
            quality = "High"
        elif min_dist < 75.0 and (deflection_deg > 20.0 or abs(speed_delta) > 8.0):
            verdict = "Possible contact"
            quality = "Moderate"
            limitations.append("Moderate trajectory deflection; cannot rule out pitch bounce, camera shake, or air turbulence without multi-angle footage.")
        elif deflection_deg < 15.0 and abs(speed_delta) < 6.0:
            verdict = "Contact not established"
            quality = "Moderate"
            limitations.append("Ball trajectory exhibits continuous smooth momentum without significant kinematic discontinuity.")
        else:
            verdict = "Possible contact"
            quality = "Low"
            limitations.append("Player proximity or deflection present, but visual ambiguity persists.")

        return BallContactResult(
            candidate_frame=candidate_frame,
            verdict=verdict,
            velocity_change=speed_delta,
            direction_deflection_deg=round(deflection_deg, 1),
            closest_player_id=closest_player_id,
            distance_to_player_px=round(min_dist, 1),
            trajectory_points=[{"frame": pt[0], "x": round(pt[1], 1), "y": round(pt[2], 1)} for pt in pts_in_window],
            evidence_quality=quality,
            limitations=limitations
        )

contact_analyzer = BallContactAnalyzer()

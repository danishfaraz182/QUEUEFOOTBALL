import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from app.schemas.analysis import BoundingBox, OffsideAnalysisResult
from app.ai.pitch_geometry import PitchCalibrator
from app.core.logging import logger

class OffsideAnalyzer:
    """
    Evaluates offside situations according to IFAB Law 11:
    - Hands and arms excluded (legal goal-scoring body parts considered: head, torso, feet).
    - Second-last opponent defines the reference offside line.
    - Ball position at pass moment considered (player behind ball is never offside).
    - Player must be in opponent's half.
    """
    def __init__(self, calibrator: Optional[PitchCalibrator] = None):
        self.calibrator = calibrator or PitchCalibrator()

    def _get_relevant_body_point(self, bbox: BoundingBox, attack_direction: str = "right") -> Tuple[float, float]:
        """
        Extracts the relevant body point for offside measurement.
        Excludes hands and arms:
        Uses the forward-most legal body point (head/torso/foot).
        """
        box_w = bbox.x2 - bbox.x1
        box_h = bbox.y2 - bbox.y1
        cx = (bbox.x1 + bbox.x2) / 2.0
        
        # Bottom 15% (feet) and upper torso
        feet_y = bbox.y2 - (box_h * 0.05)
        
        # When attacking right, forward-most point on body (excluding arm flail)
        if attack_direction == "right":
            # 85% of width towards right to avoid extended arm
            forward_x = min(bbox.x2, cx + (box_w * 0.35))
        else:
            forward_x = max(bbox.x1, cx - (box_w * 0.35))
            
        return (forward_x, feet_y)

    def analyze(
        self,
        frame_idx: int,
        timestamp_sec: float,
        players: List[BoundingBox],
        ball: Optional[BoundingBox] = None,
        pass_frame_idx: Optional[int] = None,
        target_attacker_id: Optional[int] = None,
        attack_direction: str = "right",
        img_width: int = 1280,
        img_height: int = 720
    ) -> OffsideAnalysisResult:
        limitations: List[str] = []
        pass_frame = pass_frame_idx if pass_frame_idx is not None else frame_idx

        # Separate attacking and defending players
        attackers = [p for p in players if p.team == "attacking"]
        defenders = [p for p in players if p.team == "defending"]

        # If team classification had insufficient data, classify by field half / X position
        if not attackers or not defenders:
            limitations.append("Automatic team jersey clustering had low confidence; fallback spatial separation applied.")
            # Assume attacking towards right goal (higher X)
            sorted_by_x = sorted(players, key=lambda p: (p.x1 + p.x2) / 2.0)
            mid = len(sorted_by_x) // 2
            defenders = sorted_by_x[:mid]
            attackers = sorted_by_x[mid:]

        if len(defenders) < 2:
            return OffsideAnalysisResult(
                frame_index=frame_idx,
                timestamp_sec=timestamp_sec,
                pass_frame_selected=pass_frame,
                attacker_id=None,
                attacker_point=None,
                attacker_pitch_coords=None,
                second_last_defender_id=None,
                defender_point=None,
                defender_pitch_coords=None,
                offside_line_start=None,
                offside_line_end=None,
                margin_meters=None,
                margin_pixels=None,
                is_offside=False,
                primary_assessment="Inconclusive",
                uncertainty_radius_m=0.35,
                timing_sensitivity="High",
                position_sensitivity="High",
                overall_status="Requires human review: Fewer than 2 defending players detected in camera view",
                is_pitch_calibrated=self.calibrator.is_calibrated,
                limitations=["Insufficient defending players in camera field of view to establish second-last opponent line."]
            )

        # Sort defenders by proximity to defending goal line
        # If attacking right, defending goal line is at X = 105m (higher X)
        if self.calibrator.is_calibrated:
            # Sort by pitch X coordinate
            def get_defender_pitch_dist(d: BoundingBox):
                pt_img = self._get_relevant_body_point(d, attack_direction)
                pitch_pt = self.calibrator.image_to_pitch(pt_img[0], pt_img[1])
                return pitch_pt[0] if pitch_pt else ((d.x1 + d.x2) / 2.0)
            
            defenders_sorted = sorted(defenders, key=get_defender_pitch_dist, reverse=(attack_direction == "right"))
        else:
            limitations.append("Camera uncalibrated: measurements are approximate image-space estimates, not certified pitch-plane measurements.")
            defenders_sorted = sorted(
                defenders,
                key=lambda d: self._get_relevant_body_point(d, attack_direction)[0],
                reverse=(attack_direction == "right")
            )

        # Index 0 is the last opponent (typically goalkeeper or deepest defender)
        # Index 1 is the SECOND-LAST OPPONENT establishing the offside line!
        second_last_def = defenders_sorted[1]
        def_pt_img = self._get_relevant_body_point(second_last_def, attack_direction)

        # Select target attacker
        if target_attacker_id is not None:
            attacker = next((p for p in attackers if p.track_id == target_attacker_id), None)
            if not attacker and attackers:
                attacker = attackers[0]
        else:
            # Select the attacker furthest forward (closest to defending goal)
            if self.calibrator.is_calibrated:
                def get_att_pitch_dist(a: BoundingBox):
                    pt = self._get_relevant_body_point(a, attack_direction)
                    p_pt = self.calibrator.image_to_pitch(pt[0], pt[1])
                    return p_pt[0] if p_pt else ((a.x1 + a.x2) / 2.0)
                attackers_sorted = sorted(attackers, key=get_att_pitch_dist, reverse=(attack_direction == "right"))
            else:
                attackers_sorted = sorted(
                    attackers,
                    key=lambda a: self._get_relevant_body_point(a, attack_direction)[0],
                    reverse=(attack_direction == "right")
                )
            attacker = attackers_sorted[0] if attackers_sorted else None

        if not attacker:
            return OffsideAnalysisResult(
                frame_index=frame_idx,
                timestamp_sec=timestamp_sec,
                pass_frame_selected=pass_frame,
                attacker_id=None,
                attacker_point=None,
                attacker_pitch_coords=None,
                second_last_defender_id=second_last_def.track_id,
                defender_point=[def_pt_img[0], def_pt_img[1]],
                defender_pitch_coords=None,
                offside_line_start=None,
                offside_line_end=None,
                margin_meters=None,
                margin_pixels=None,
                is_offside=False,
                primary_assessment="Inconclusive",
                uncertainty_radius_m=0.30,
                timing_sensitivity="Moderate",
                position_sensitivity="Moderate",
                overall_status="Requires human review: No candidate attacking player identified",
                is_pitch_calibrated=self.calibrator.is_calibrated,
                limitations=["No attacking player in target forward zone."]
            )

        att_pt_img = self._get_relevant_body_point(attacker, attack_direction)

        # Geometry & Margin calculation
        margin_m = None
        margin_px = None
        is_offside = False
        att_pitch = None
        def_pitch = None
        line_start = None
        line_end = None

        if self.calibrator.is_calibrated:
            att_pitch = self.calibrator.image_to_pitch(att_pt_img[0], att_pt_img[1])
            def_pitch = self.calibrator.image_to_pitch(def_pt_img[0], def_pt_img[1])

            if att_pitch and def_pitch:
                # Distance to opponent goal line (Goal at X = 105 for right attack)
                if attack_direction == "right":
                    # Attacker X > Defender X means attacker is closer to Goal 2
                    margin_m = att_pitch[0] - def_pitch[0]
                else:
                    margin_m = def_pitch[0] - att_pitch[0]

                # Offside line in image space projected from pitch line X = def_pitch[0]
                l_start, l_end = self.calibrator.get_offside_line_image_coords(def_pitch[0], img_width, img_height)
                if l_start and l_end:
                    line_start = [l_start[0], l_start[1]]
                    line_end = [l_end[0], l_end[1]]

                # Ball position check: if ball is closer to goal line than attacker, not offside
                if ball is not None:
                    ball_cx = (ball.x1 + ball.x2) / 2.0
                    ball_cy = (ball.y1 + ball.y2) / 2.0
                    ball_pitch = self.calibrator.image_to_pitch(ball_cx, ball_cy)
                    if ball_pitch:
                        if attack_direction == "right" and ball_pitch[0] > att_pitch[0]:
                            margin_m = -abs(margin_m)  # Behind ball
                            limitations.append("Attacker is behind the ball at pass release moment (IFAB Law 11 exception).")
                        elif attack_direction == "left" and ball_pitch[0] < att_pitch[0]:
                            margin_m = -abs(margin_m)
                            limitations.append("Attacker is behind the ball at pass release moment (IFAB Law 11 exception).")

                # Opponent half check (X > 52.5 for right attack)
                in_opponent_half = att_pitch[0] >= (self.calibrator.pitch_length / 2.0) if attack_direction == "right" else att_pitch[0] <= (self.calibrator.pitch_length / 2.0)
                if not in_opponent_half:
                    margin_m = -1.0
                    limitations.append("Attacker is in own half of the pitch (not in offside position under Law 11).")

                is_offside = (margin_m > 0.05)
        
        if margin_m is None:
            # Fallback image space calculation
            dx = (att_pt_img[0] - def_pt_img[0]) if attack_direction == "right" else (def_pt_img[0] - att_pt_img[0])
            margin_px = float(dx)
            is_offside = margin_px > 10.0
            # Rough conversion for display: ~30 pixels per meter in tactical mid-shot
            margin_m = float(margin_px / 35.0)
            line_start = [def_pt_img[0], 0.0]
            line_end = [def_pt_img[0], float(img_height)]

        # Positional uncertainty radius (based on detector confidence and typical pixel resolution)
        conf_factor = (1.0 - min(attacker.confidence, second_last_def.confidence))
        uncertainty_radius_m = round(float(0.12 + (conf_factor * 0.20)), 3)

        # Sensitivity metrics
        abs_margin = abs(margin_m) if margin_m is not None else 0.0
        if abs_margin < uncertainty_radius_m:
            pos_sens = "High"
            timing_sens = "High"
            assessment = "Potential Offside (Margin within uncertainty band)" if is_offside else "Potential Onside (Margin within uncertainty band)"
            status = "Requires human review: Tight margin within positional uncertainty envelope (±" + f"{uncertainty_radius_m:.2f}m)"
        elif abs_margin < 0.60:
            pos_sens = "Moderate"
            timing_sens = "Moderate"
            assessment = "Potential Offside" if is_offside else "Onside Position"
            status = "Evidence available: Close decision with moderate stability"
        else:
            pos_sens = "Low"
            timing_sens = "Low"
            assessment = "Clear Offside Position" if is_offside else "Clear Onside Position"
            status = "Evidence available: Stable geometric separation"

        return OffsideAnalysisResult(
            frame_index=frame_idx,
            timestamp_sec=timestamp_sec,
            pass_frame_selected=pass_frame,
            attacker_id=attacker.track_id,
            attacker_point=[att_pt_img[0], att_pt_img[1]],
            attacker_pitch_coords=[att_pitch[0], att_pitch[1]] if att_pitch else None,
            second_last_defender_id=second_last_def.track_id,
            defender_point=[def_pt_img[0], def_pt_img[1]],
            defender_pitch_coords=[def_pitch[0], def_pitch[1]] if def_pitch else None,
            offside_line_start=line_start,
            offside_line_end=line_end,
            margin_meters=round(margin_m, 3) if margin_m is not None else None,
            margin_pixels=round(margin_px, 1) if margin_px is not None else None,
            is_offside=is_offside,
            primary_assessment=assessment,
            uncertainty_radius_m=uncertainty_radius_m,
            timing_sensitivity=timing_sens,
            position_sensitivity=pos_sens,
            overall_status=status,
            is_pitch_calibrated=self.calibrator.is_calibrated,
            limitations=limitations
        )

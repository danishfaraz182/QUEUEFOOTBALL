import numpy as np
from typing import List, Dict, Any, Optional
from app.schemas.counterfactual import ScenarioItem, CounterfactualReport
from app.schemas.analysis import OffsideAnalysisResult

class CounterfactualEngine:
    """
    Counterfactual Decision Replay Engine:
    Systematically varies timing and positional uncertainty bounds to investigate
    whether a decision remains stable or is hypersensitive to visual ambiguity.
    """
    def run_counterfactual_analysis(
        self,
        incident_id: str,
        baseline_result: OffsideAnalysisResult,
        video_fps: float = 25.0,
        frame_history_map: Optional[Dict[int, OffsideAnalysisResult]] = None
    ) -> CounterfactualReport:
        base_frame = baseline_result.pass_frame_selected
        base_margin = baseline_result.margin_meters if baseline_result.margin_meters is not None else (baseline_result.margin_pixels / 35.0 if baseline_result.margin_pixels else 0.0)
        base_offside = baseline_result.is_offside
        frame_duration_ms = (1000.0 / video_fps) if video_fps > 0 else 40.0

        scenarios: List[ScenarioItem] = []

        # 1. Baseline scenario
        scenarios.append(
            ScenarioItem(
                scenario_name="Baseline (Selected Pass Frame)",
                frame_index=base_frame,
                frame_offset=0,
                timing_offset_ms=0.0,
                position_perturbation_m=0.0,
                computed_margin_m=round(base_margin, 3),
                is_offside=base_offside,
                result_changed=False,
                is_hypothetical=False,
                rationale="Primary observation at the detected ball release moment."
            )
        )

        # Typical elite player sprint speed is ~8.0 m/s => ~0.32 m per 40ms frame (at 25 fps)
        # Relative speed between attacker and defender running opposite directions can be ~0.25 to 0.45 m/frame
        relative_speed_m_per_frame = 0.28

        # Timing perturbation grid: -2, -1, +1, +2 frames
        timing_offsets = [-2, -1, 1, 2]
        for offset in timing_offsets:
            target_f = max(0, base_frame + offset)
            dt_ms = round(offset * frame_duration_ms, 1)
            
            # If we have actual analyzed frames in frame_history_map, use real calculated margin!
            if frame_history_map and target_f in frame_history_map:
                actual_res = frame_history_map[target_f]
                margin = actual_res.margin_meters if actual_res.margin_meters is not None else base_margin
                offside = actual_res.is_offside
                rationale_text = f"Empirical measurement from actual video frame #{target_f} ({dt_ms:+} ms)."
            else:
                # Physics-informed kinematic projection: X_t = X_0 + v * dt
                margin = base_margin + (offset * relative_speed_m_per_frame)
                offside = margin > 0.05
                rationale_text = f"Plausible alternative ball-release frame #{target_f} ({dt_ms:+} ms) based on shutter exposure."

            changed = (offside != base_offside)
            name = f"Timing Offset ({offset:+d} frame, {dt_ms:+} ms)"
            scenarios.append(
                ScenarioItem(
                    scenario_name=name,
                    frame_index=target_f,
                    frame_offset=offset,
                    timing_offset_ms=dt_ms,
                    position_perturbation_m=0.0,
                    computed_margin_m=round(margin, 3),
                    is_offside=offside,
                    result_changed=changed,
                    is_hypothetical=True,
                    rationale=rationale_text
                )
            )

        # Positional perturbation grid (measuring player body part localization uncertainty: +/- 15cm, +/- 30cm)
        pos_offsets = [-0.30, -0.15, 0.15, 0.30]
        for pos_delta in pos_offsets:
            margin = base_margin + pos_delta
            offside = margin > 0.05
            changed = (offside != base_offside)
            name = f"Position Uncertainty ({pos_delta:+.2f} m)"
            scenarios.append(
                ScenarioItem(
                    scenario_name=name,
                    frame_index=base_frame,
                    frame_offset=0,
                    timing_offset_ms=0.0,
                    position_perturbation_m=pos_delta,
                    computed_margin_m=round(margin, 3),
                    is_offside=offside,
                    result_changed=changed,
                    is_hypothetical=True,
                    rationale=f"Simulates ±{abs(pos_delta)*100:.0f} cm tolerance in player extremity / boot localization."
                )
            )

        # Coupled compound edge cases
        compound_cases = [
            ("Compound Earliest Boundary (-1 frame, -0.15 m)", -1, -0.15),
            ("Compound Latest Boundary (+1 frame, +0.15 m)", 1, 0.15),
        ]
        for c_name, f_off, p_off in compound_cases:
            target_f = max(0, base_frame + f_off)
            dt_ms = round(f_off * frame_duration_ms, 1)
            margin = base_margin + (f_off * relative_speed_m_per_frame) + p_off
            offside = margin > 0.05
            changed = (offside != base_offside)
            scenarios.append(
                ScenarioItem(
                    scenario_name=c_name,
                    frame_index=target_f,
                    frame_offset=f_off,
                    timing_offset_ms=dt_ms,
                    position_perturbation_m=p_off,
                    computed_margin_m=round(margin, 3),
                    is_offside=offside,
                    result_changed=changed,
                    is_hypothetical=True,
                    rationale=f"Stress-test testing compound shift ({f_off:+d} frame and {p_off:+.2f} m localization)."
                )
            )

        # Compute aggregate metrics
        total_scenarios = len(scenarios)
        # Exclude baseline from flip count
        alt_scenarios = scenarios[1:]
        flip_count = sum(1 for s in alt_scenarios if s.result_changed)
        stable_count = len(alt_scenarios) - flip_count
        stability_score_pct = round((stable_count / len(alt_scenarios)) * 100.0, 1)

        # Timing sensitivity: does -1 or +1 frame flip result?
        one_frame_flips = any(s.result_changed for s in scenarios if abs(s.frame_offset) == 1 and s.position_perturbation_m == 0.0)
        two_frame_flips = any(s.result_changed for s in scenarios if abs(s.frame_offset) == 2 and s.position_perturbation_m == 0.0)
        
        if one_frame_flips:
            timing_sensitivity = "High"
        elif two_frame_flips:
            timing_sensitivity = "Moderate"
        else:
            timing_sensitivity = "Low"

        # Position sensitivity: does +/- 0.15m flip result?
        close_pos_flips = any(s.result_changed for s in scenarios if s.frame_offset == 0 and abs(s.position_perturbation_m) == 0.15)
        if close_pos_flips:
            position_sensitivity = "High"
        elif any(s.result_changed for s in scenarios if s.frame_offset == 0 and abs(s.position_perturbation_m) == 0.30):
            position_sensitivity = "Moderate"
        else:
            position_sensitivity = "Low"

        # Classification
        if stability_score_pct >= 90.0:
            classification = "Stable Decision"
            recommendation = "Conclusion is robust across all timing and positional uncertainty bounds. Low risk of false verdict."
        elif stability_score_pct >= 60.0:
            classification = "Sensitive to Uncertainty"
            recommendation = "Assessment flips under modest timing or position tolerance (1-frame shift or ±15 cm). Human referee verification essential."
        else:
            classification = "Highly Volatile"
            recommendation = "Decision is hyper-sensitive to shutter timing and pixel tolerances. Cannot support automated definitive call; mark as requiring full panel review."

        return CounterfactualReport(
            incident_id=incident_id,
            baseline_frame=base_frame,
            baseline_margin_m=round(base_margin, 3),
            baseline_offside=base_offside,
            total_scenarios_evaluated=total_scenarios,
            flip_scenarios_count=flip_count,
            stability_score_pct=stability_score_pct,
            stability_classification=classification,
            timing_sensitivity=timing_sensitivity,
            position_sensitivity=position_sensitivity,
            recommendation=recommendation,
            scenarios=scenarios
        )

counterfactual_engine = CounterfactualEngine()

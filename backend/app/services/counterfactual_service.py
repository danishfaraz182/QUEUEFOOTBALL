from typing import Dict, Any, Optional
from sqlalchemy.orm import Session
from app.db.repository import IncidentRepository, CounterfactualRepository, VideoRepository
from app.ai.uncertainty import counterfactual_engine
from app.schemas.counterfactual import CounterfactualReport
from app.schemas.analysis import OffsideAnalysisResult

class CounterfactualService:
    @staticmethod
    def run_incident_counterfactual(
        db: Session,
        incident_id: str,
        custom_pass_frame: Optional[int] = None
    ) -> CounterfactualReport:
        incident = IncidentRepository.get_by_id(db, incident_id)
        if not incident:
            raise ValueError(f"Incident {incident_id} not found.")

        video = VideoRepository.get_by_id(db, incident.video_id)
        fps = video.fps if video else 25.0

        ev = incident.evidence_metadata or {}
        unc = incident.uncertainty_metadata or {}

        # Reconstruct baseline OffsideAnalysisResult from persisted incident metadata
        pass_f = custom_pass_frame if custom_pass_frame is not None else incident.frame_index
        margin_m = incident.margin_meters if incident.margin_meters is not None else 0.0
        is_offside = (margin_m > 0.05)

        baseline_res = OffsideAnalysisResult(
            frame_index=incident.frame_index,
            timestamp_sec=incident.timestamp_sec,
            pass_frame_selected=pass_f,
            attacker_id=ev.get("attacker_id"),
            attacker_point=ev.get("attacker_point"),
            attacker_pitch_coords=ev.get("attacker_pitch_coords"),
            second_last_defender_id=ev.get("second_last_defender_id"),
            defender_point=ev.get("defender_point"),
            defender_pitch_coords=ev.get("defender_pitch_coords"),
            offside_line_start=ev.get("offside_line_start"),
            offside_line_end=ev.get("offside_line_end"),
            margin_meters=margin_m,
            margin_pixels=None,
            is_offside=is_offside,
            primary_assessment=incident.ai_assessment,
            uncertainty_radius_m=unc.get("uncertainty_radius_m", 0.25),
            timing_sensitivity=unc.get("timing_sensitivity", "Moderate"),
            position_sensitivity=unc.get("position_sensitivity", "Moderate"),
            overall_status=incident.status,
            is_pitch_calibrated=ev.get("is_pitch_calibrated", True),
            limitations=ev.get("limitations", [])
        )

        report = counterfactual_engine.run_counterfactual_analysis(
            incident_id=incident_id,
            baseline_result=baseline_res,
            video_fps=fps
        )

        # Persist scenarios into database
        scenario_records = [
            {
                "scenario_name": s.scenario_name,
                "frame_offset": s.frame_offset,
                "timing_offset_ms": s.timing_offset_ms,
                "position_perturbation_m": s.position_perturbation_m,
                "computed_margin_m": s.computed_margin_m,
                "is_offside": s.is_offside,
                "result_changed": s.result_changed,
                "is_hypothetical": s.is_hypothetical,
                "rationale": s.rationale
            }
            for s in report.scenarios
        ]
        CounterfactualRepository.bulk_create(db, incident_id, scenario_records)

        # Update incident uncertainty metadata with latest stability results
        updated_unc = dict(incident.uncertainty_metadata or {})
        updated_unc["stability_score_pct"] = report.stability_score_pct
        updated_unc["stability_classification"] = report.stability_classification
        updated_unc["timing_sensitivity"] = report.timing_sensitivity
        updated_unc["position_sensitivity"] = report.position_sensitivity
        updated_unc["recommendation"] = report.recommendation

        IncidentRepository.update_assessment(db, incident_id, {"uncertainty_metadata": updated_unc})

        return report

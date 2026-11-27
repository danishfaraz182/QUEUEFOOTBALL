from app.schemas.analysis import OffsideAnalysisResult
from app.ai.uncertainty import counterfactual_engine

def test_counterfactual_stability_tight_call():
    # Very tight offside call (+0.08m margin)
    baseline = OffsideAnalysisResult(
        frame_index=50,
        timestamp_sec=2.0,
        pass_frame_selected=50,
        attacker_id=1,
        attacker_point=[800.0, 350.0],
        attacker_pitch_coords=[85.08, 30.0],
        second_last_defender_id=2,
        defender_point=[780.0, 320.0],
        defender_pitch_coords=[85.00, 28.0],
        offside_line_start=[780.0, 50.0],
        offside_line_end=[780.0, 680.0],
        margin_meters=0.08,
        margin_pixels=15.0,
        is_offside=True,
        primary_assessment="Potential Offside",
        uncertainty_radius_m=0.20,
        timing_sensitivity="High",
        position_sensitivity="High",
        overall_status="Requires review",
        is_pitch_calibrated=True,
        limitations=[]
    )

    report = counterfactual_engine.run_counterfactual_analysis(
        incident_id="test_inc_1",
        baseline_result=baseline,
        video_fps=25.0
    )

    assert report.total_scenarios_evaluated > 5
    assert report.baseline_offside is True
    # In a tight 8cm call, 1 frame shift or -15cm perturbation should flip the call to onside
    assert report.flip_scenarios_count > 0
    assert report.stability_classification in ["Sensitive to Uncertainty", "Highly Volatile"]
    assert report.timing_sensitivity in ["High", "Moderate"]

def test_counterfactual_stability_clear_call():
    # Clear 1.8m offside call
    baseline = OffsideAnalysisResult(
        frame_index=50,
        timestamp_sec=2.0,
        pass_frame_selected=50,
        attacker_id=1,
        attacker_point=[890.0, 350.0],
        attacker_pitch_coords=[86.80, 30.0],
        second_last_defender_id=2,
        defender_point=[780.0, 320.0],
        defender_pitch_coords=[85.00, 28.0],
        offside_line_start=[780.0, 50.0],
        offside_line_end=[780.0, 680.0],
        margin_meters=1.80,
        margin_pixels=60.0,
        is_offside=True,
        primary_assessment="Clear Offside Position",
        uncertainty_radius_m=0.15,
        timing_sensitivity="Low",
        position_sensitivity="Low",
        overall_status="Evidence available",
        is_pitch_calibrated=True,
        limitations=[]
    )

    report = counterfactual_engine.run_counterfactual_analysis(
        incident_id="test_inc_2",
        baseline_result=baseline,
        video_fps=25.0
    )

    assert report.flip_scenarios_count == 0
    assert report.stability_score_pct == 100.0
    assert report.stability_classification == "Stable Decision"
    assert report.timing_sensitivity == "Low"

import pytest
from app.schemas.analysis import BoundingBox
from app.ai.pitch_geometry import PitchCalibrator
from app.ai.offside_analyzer import OffsideAnalyzer

def test_offside_analyzer_second_last_opponent():
    calibrator = PitchCalibrator()
    calibrator.set_default_broadcast_perspective(1280, 720)
    analyzer = OffsideAnalyzer(calibrator)

    # 3 defenders:
    # 1 Goalkeeper near goal (X=102m, right side of screen)
    # 1 Deep defender (X=90m) -> Second-last opponent!
    # 1 Higher defender (X=75m)
    gk = BoundingBox(x1=1000, y1=300, x2=1040, y2=400, confidence=0.9, class_id=0, class_name="person", track_id=1, team="defending")
    cb1 = BoundingBox(x1=780, y1=250, x2=820, y2=350, confidence=0.88, class_id=0, class_name="person", track_id=2, team="defending")
    cb2 = BoundingBox(x1=500, y1=200, x2=540, y2=300, confidence=0.85, class_id=0, class_name="person", track_id=3, team="defending")

    # Attacker beyond cb1 (nearer to goal)
    attacker_offside = BoundingBox(x1=840, y1=320, x2=880, y2=420, confidence=0.92, class_id=0, class_name="person", track_id=10, team="attacking")

    result = analyzer.analyze(
        frame_idx=100,
        timestamp_sec=4.0,
        players=[gk, cb1, cb2, attacker_offside],
        attack_direction="right",
        img_width=1280,
        img_height=720
    )

    assert result.second_last_defender_id == 2  # cb1 correctly identified as second-last opponent
    assert result.attacker_id == 10
    assert result.is_offside is True
    assert result.margin_meters > 0

def test_onside_position():
    calibrator = PitchCalibrator()
    calibrator.set_default_broadcast_perspective(1280, 720)
    analyzer = OffsideAnalyzer(calibrator)

    gk = BoundingBox(x1=1000, y1=300, x2=1040, y2=400, confidence=0.9, class_id=0, class_name="person", track_id=1, team="defending")
    cb1 = BoundingBox(x1=780, y1=250, x2=820, y2=350, confidence=0.88, class_id=0, class_name="person", track_id=2, team="defending")
    cb2 = BoundingBox(x1=500, y1=200, x2=540, y2=300, confidence=0.85, class_id=0, class_name="person", track_id=3, team="defending")

    # Attacker behind cb1 (onside)
    attacker_onside = BoundingBox(x1=700, y1=320, x2=740, y2=420, confidence=0.92, class_id=0, class_name="person", track_id=11, team="attacking")

    result = analyzer.analyze(
        frame_idx=100,
        timestamp_sec=4.0,
        players=[gk, cb1, cb2, attacker_onside],
        attack_direction="right",
        img_width=1280,
        img_height=720
    )

    assert result.is_offside is False
    assert result.margin_meters < 0

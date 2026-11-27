import pytest
import numpy as np
from app.ai.pitch_geometry import PitchCalibrator

def test_pitch_calibrator_default():
    calibrator = PitchCalibrator()
    calibrator.set_default_broadcast_perspective(1280, 720)
    assert calibrator.is_calibrated is True
    assert calibrator.H_img2pitch is not None
    assert calibrator.H_pitch2img is not None

def test_homography_roundtrip():
    calibrator = PitchCalibrator()
    calibrator.set_default_broadcast_perspective(1280, 720)
    
    # Test point on pitch
    test_x, test_y = 90.0, 34.0
    img_pt = calibrator.pitch_to_image(test_x, test_y)
    assert img_pt is not None
    
    # Project back to pitch
    pitch_pt = calibrator.image_to_pitch(img_pt[0], img_pt[1])
    assert pitch_pt is not None
    assert pytest.approx(pitch_pt[0], abs=0.1) == test_x
    assert pytest.approx(pitch_pt[1], abs=0.1) == test_y

def test_offside_line_endpoints():
    calibrator = PitchCalibrator()
    calibrator.set_default_broadcast_perspective(1280, 720)
    pt_top, pt_bottom = calibrator.get_offside_line_image_coords(85.0, 1280, 720)
    assert pt_top is not None
    assert pt_bottom is not None
    assert len(pt_top) == 2
    assert len(pt_bottom) == 2

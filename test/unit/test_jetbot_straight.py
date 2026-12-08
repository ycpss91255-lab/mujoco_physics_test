import math
import os

import pytest

from src.script import exp_jetbot_straight as experiment


def test_calibration_recovers_radius_and_track():
    straight = [(20, 20, 0.67), (40, 40, 1.34)]
    turn = [(-2, 2, 4 * 0.0335 / 0.1204), (3, -3, -6 * 0.0335 / 0.1204)]
    assert experiment.fit_geometry(straight, turn) == pytest.approx((0.0335, 0.1204))


def test_straight_wheel_angles_cannot_identify_track():
    with pytest.raises(ValueError, match="track"):
        experiment.fit_geometry([(20, 20, 0.67)], [(10, 10, 0)])


def test_staged_jetbot_travels_and_calibrates():
    if os.environ.get("GITHUB_ACTIONS") == "true" or not experiment.model_path().is_file():
        pytest.skip("needs local models: converted/jetbot-4.2.xml")
    pytest.importorskip("mujoco")
    geometry, runs = experiment.measure()
    assert geometry["collision_radius_m"] == pytest.approx([0.0335, 0.0335])
    assert geometry["contact_track_m"] == pytest.approx(0.1204, abs=0.0001)
    for run in runs.values():
        metrics = run["metrics"]
        assert 2 < metrics["forward_m"] < 5
        assert math.isfinite(metrics["heading_error_deg"])
    assert geometry["effective_track_m"] == pytest.approx(geometry["contact_track_m"], rel=0.2)

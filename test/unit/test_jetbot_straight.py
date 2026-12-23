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
    assert {"B 60 Hz", "B 120 Hz", "B 240 Hz", "B 480 Hz", "B PGS 240 Hz"} <= runs.keys()
    for hz in (60, 120, 240, 480):
        run = runs[f"B {hz} Hz"]
        assert run["physics_hz"] == hz
        window = run["heading_deg_60hz"][4 * experiment.HZ:]
        assert len(window) == 481
        assert run["metrics"]["steady_heading_mean_deg"] == pytest.approx(sum(window) / len(window))
        assert run["metrics"]["steady_heading_ptp_deg"] == pytest.approx(max(window) - min(window))
    assert geometry["collision_radius_m"] == pytest.approx([0.0335, 0.0335])
    assert geometry["contact_track_m"] == pytest.approx(0.1204, abs=0.0001)
    for mu in (0.25, 0.5, 1):
        assert f"Drive 600 Hz ground {mu}" in runs
    for name, run in runs.items():
        metrics = run["metrics"]
        assert metrics["wheel_tracking_loss_m"] + metrics["rolling_loss_m"] + metrics[
            "heading_projection_loss_m"] == pytest.approx(metrics["command_no_slip_m"] - metrics["forward_m"])
        if run["caster_drag"] and run["physics_hz"] == 60:
            assert 0 < metrics["forward_m"] < runs["B 60 Hz"]["metrics"]["forward_m"]
        else:
            assert 2 < metrics["forward_m"] < 5
        assert math.isfinite(metrics["heading_error_deg"])
    assert geometry["effective_track_m"] == pytest.approx(geometry["contact_track_m"], rel=0.2)


def test_video_proof_rejects_missing_decoded_frame():
    stream = dict(avg_frame_rate="60/1", nb_read_frames="1439", duration="24.000000")
    with pytest.raises(ValueError, match="frame"):
        experiment.validate_video(stream, 1440, 1440)


def test_trial_starts_at_rest():
    if os.environ.get("GITHUB_ACTIONS") == "true" or not experiment.model_path().is_file():
        pytest.skip("needs local models: converted/jetbot-4.2.xml")
    mujoco = pytest.importorskip("mujoco")
    model = mujoco.MjModel.from_xml_path(str(experiment.model_path()))

    def check_start(model, data, row):
        assert max(abs(data.qvel)) < 1e-6

    experiment.trial(model, "velocity", (10, 10), duration=1 / experiment.HZ, capture=check_start)


def test_heading_window_excludes_startup_and_measures_oscillation():
    np = pytest.importorskip("numpy")
    t = np.arange(721) / 60
    yaw = np.where(t < 4, 20, 1 + np.sin(2 * np.pi * t))
    trace = np.column_stack((t, t, t, np.deg2rad(yaw), t, t, t))
    metrics = experiment.summarize(trace, 10, 0.0335)
    assert "yaw_deg_min" not in metrics
    assert metrics["steady_heading_mean_deg"] == pytest.approx(1)
    assert metrics["steady_heading_ptp_deg"] == pytest.approx(2)

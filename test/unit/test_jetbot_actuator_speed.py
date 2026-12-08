import pytest

from src.script.exp_jetbot_actuator_speed import DT, Drive, metrics, model_path, trial


def test_rise_uses_late_plateau_and_reports_unreached_command():
    samples = [(0, 0, 0), (1, 1, 2), (2, 5, 4), (3, 5, 5)]
    summary = metrics(samples, window=1)
    assert summary["tail_mean_rad_s"] == [5, 5]
    assert summary["rise_10_to_90_s"] == [1, 2]
    assert summary["first_at_90_percent_command_s"] == [None, None]


def test_local_jetbot_affine_drive_matches_velocity_servo():
    path = model_path()
    if not path.is_file():
        pytest.skip("needs local models: converted/jetbot-4.2.xml")
    pytest.importorskip("mujoco")
    drive = Drive(0, 0.02, 0.3)
    velocity = trial(path, drive, "velocity", "Newton", "air", 0.1, duration=1)
    general = trial(path, drive, "general", "Newton", "air", 0.1, duration=1)
    assert velocity["trace"] == general["trace"]
    first_step = velocity["trace"][1]
    assert first_step[0] == pytest.approx(DT)
    assert first_step[5:7] == pytest.approx([0.2, 0.2])
    assert velocity["peak_contacts"] == 0
    assert velocity["summary"]["tail_mean_rad_s"][0] > 0
    ground = trial(path, drive, "velocity", "Newton", "ground", 0.1, duration=0.1)
    assert ground["initial_contacts"] > 0

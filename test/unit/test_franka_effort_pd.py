import pytest

from src.script import exp_franka_effort_pd as experiment


def test_tracks_commanded_joints_and_holds_other_targets():
    initial = [0.1, 0.2, 0.3, -1.0, 0.5, 0.6, 0.7]

    assert experiment.target_positions(initial) == [
        0.5, 0.2, 0.3, -2.0, 0.5, 0.6, 0.7,
    ]


@pytest.mark.skipif(not experiment.model_path().is_file(), reason="needs local models")
def test_franka_effort_pd_fixture_completes_baseline():
    result = experiment.trial(experiment.CASES[0], "Newton", "implicitfast")
    assert result["finite_samples"] == result["planned_samples"]
    assert result["nonfinite_samples"] == 0
    assert result["peak_joint_speed_rad_s"] > 0

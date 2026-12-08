import pytest

from src.script import exp_openbase_velocity as lane


def test_settling_ignores_early_crossing_before_later_excursion():
    assert lane.settling_time([0.1, 0.2, 0.3, 0.4], [1, 0, -1, 0], 0.1) == 0.4
    assert lane.settling_time([0.1, 0.2], [0, 1], 0.1) is None
    assert lane.settling_time([0.1, 0.2], [0, 0], 0.1) == 0.1


def test_staged_openbase_wheel_commands_and_ground_response():
    source = lane.model_path()
    if not source.is_file():
        pytest.skip(f"needs local models: {lane.MODEL} under ISAAC_TEST_MODELS")
    pytest.importorskip("mujoco")
    rows = [lane.trial(source, name, grounded, targets)
            for name, (grounded, targets) in lane.CASES.items()]

    assert [check["id"] for check in lane.checks(rows) if not check["pass"]] == []
    for row in rows:
        assert len(row["samples"]) == 400 * lane.SUBSTEPS
        assert row["samples"][-1]["t_s"] == pytest.approx(400 / 60)
        assert row["inverse_kinematic_rows"][1] == pytest.approx([1, 0, 0.04])
        assert len(row["passive_peak_abs_radps"]) == row["target_radps"].count(0)

    assert rows[1]["nominal_target_twist"][0] > 0
    assert rows[3]["mean_body_twist"][2] > 0
    assert rows[4]["mean_body_twist"] == pytest.approx([0, 0, 0])

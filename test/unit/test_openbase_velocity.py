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

    for row in rows[:3]:
        assert len(row.get("mean_contact_arms_m", [])) == 3
        assert abs(row["contact_arm_yaw_bias_radps"]) < abs(row["yaw_bias_radps"])
    assert all(law["pass"] for law in lane.twist_laws(rows))
    assert rows[1]["nominal_target_twist"][0] > 0
    assert rows[3]["mean_body_twist"][2] > 0
    assert rows[4]["mean_body_twist"] == pytest.approx([0, 0, 0])
    assert list(rows[4]["settling_s"].values()) == pytest.approx([lane.DT] * 3)


def test_twist_laws_gate_both_predictions_and_exclude_fixed():
    row = dict(grounded=True, case="back", mean_body_twist=[0, 0, 1],
               mean_wheel_predicted_twist=[0, 0, 0.92], nominal_target_twist=[0, 0, 0.8])
    laws = lane.twist_laws([row, dict(grounded=False)])
    assert [law["pass"] for law in laws] == [True, False]
    row["mean_body_twist"][1] = -0.02
    assert not any(law["pass"] for law in lane.twist_laws([row]))


def test_bias_separates_constant_offset_from_yaw_variation():
    samples = [dict(body_twist=[0, 0, yaw], wheel_predicted_twist=[0, 0, 1])
               for yaw in (1.05, 1.15)]
    assert lane.yaw_errors(samples) == pytest.approx((0.1, 0.05))


def test_staged_drive_damping_by_base_condition():
    source = lane.model_path()
    if not source.is_file():
        pytest.skip(f"needs local models: {lane.MODEL} under ISAAC_TEST_MODELS")
    pytest.importorskip("mujoco")
    for grounded, gain in ((False, 1000), (True, 0.02)):
        model = lane.drive_model(source, grounded)
        assert model.actuator_gainprm[:, 0].tolist() == pytest.approx([gain] * 3)
        assert model.actuator_biasprm[:, 1].tolist() == [0] * 3
        assert model.actuator_biasprm[:, 2].tolist() == pytest.approx([-gain] * 3)

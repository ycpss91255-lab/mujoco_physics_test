import pytest


@pytest.fixture(scope="module")
def measurements():
    pytest.importorskip("mujoco")
    from src.script.exp_l2_l3_articulation_realization import run

    return run()[0]


def test_prismatic_drive_levels(measurements):
    drives = measurements["drives"]
    assert drives[0]["peak_tracking_error_m"] == pytest.approx(0, abs=1e-12)
    assert all(lane["transverse_error_m"] < 1e-10 for lane in drives)
    assert drives[1]["settled_droop_m"] > drives[2]["settled_droop_m"] > 0
    for lane in drives[1:]:
        assert lane["settled_droop_m"] == pytest.approx(lane["predicted_droop_m"], rel=0.01)


def test_contact_pushes_and_releases_while_weld_pulls(measurements):
    contact, weld = measurements["interfaces"]
    assert contact["peak_forward_force_n"] > 1
    assert contact["min_normal_force_n"] >= 0
    assert contact["retreat_min_force_n"] >= -1e-10
    assert contact["separated_retreat_force_max_n"] == pytest.approx(0, abs=1e-10)
    assert contact["separated_retreat_steps"] > 0
    assert weld["retreat_min_force_n"] < -1


def test_hinge_relaxes_under_gravity(measurements):
    hybrid = measurements["hybrid"]
    assert hybrid["hinge_excursion_rad"] > 0.1
    assert hybrid["settled_droop_m"] == pytest.approx(hybrid["predicted_droop_m"], rel=0.01)


def test_prismatic_limit_under_overcommand(measurements):
    limit = measurements["limit"]
    assert 0 < limit["settled_limit_violation_m"] < 0.001
    assert limit["peak_limit_violation_m"] < 0.005


def test_se2_motion_against_stationary_control(measurements):
    hybrid = measurements["hybrid"]
    assert hybrid.get("x_span_m", 0) > .5
    assert hybrid["y_span_m"] > .1
    assert hybrid["yaw_span_rad"] > .5
    assert hybrid["hinge_delta_vs_static_rad"] < 1e-10
    assert hybrid["lift_delta_vs_static_m"] < 1e-10
    assert hybrid["settled_sub_mm"] is False


def test_tick_force_balance(measurements):
    contact, weld = measurements["interfaces"]
    assert contact.get("peak_force_balance_error_n", float("inf")) < 1e-8
    assert weld["peak_force_balance_error_n"] < 1e-8
    assert 14 < contact["retreat_peak_force_n"] < 16


def test_archived_limit_load(measurements):
    limit = measurements["limit"]
    assert limit.get("overcommand_m") == 1.5
    assert limit["peak_effort_n"] > 1e5
    assert limit["saturated_steps"] == 0


def test_held_joint_responds_to_base_acceleration(measurements):
    lanes = measurements.get("base_carry", [])
    assert len(lanes) == 4
    for lane in lanes:
        assert lane["travel_m"] == pytest.approx(lane["acceleration_m_s2"] / 2, abs=.001)
        assert lane["peak_accel_rad"] == pytest.approx(lane["static_prediction_rad"], rel=.02)
        assert lane["peak_accel_rad"] > 1e-4
        assert lane["peak_decel_rad"] == pytest.approx(lane["peak_accel_rad"], rel=.01)
        assert lane["residual_rad"] < 1e-6

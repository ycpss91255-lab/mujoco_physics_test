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


def test_mocap_carries_dynamic_chain(measurements):
    hybrid = measurements["hybrid"]
    assert hybrid["base_tracking_error_m"] < 1e-10
    assert hybrid["mount_error_m"] < 1e-10
    assert hybrid["hinge_excursion_rad"] > 0.1
    assert hybrid["settled_droop_m"] == pytest.approx(hybrid["predicted_droop_m"], rel=0.01)


def test_prismatic_limit_under_overcommand(measurements):
    limit = measurements["limit"]
    assert 0 < limit["settled_limit_violation_m"] < 0.001
    assert limit["peak_limit_violation_m"] < 0.005

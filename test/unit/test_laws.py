import math

import pytest

from src.script.common import laws


def test_sag():
    assert laws.sag_mm(10, 5000) == pytest.approx(19.62)
    assert laws.slope([1, 10, 100], [100, 10, 1]) == pytest.approx(-1)


def test_serial_load():
    assert laws.supported_masses([5, 5, 5]) == [15, 10, 5]


def test_gain_units():
    assert laws.engine_gain(2, "hinge") == pytest.approx(360 / math.pi)
    assert laws.engine_gain(2, "slide") == 2
    assert laws.effective_gain(1, 0.00125) == 800


def test_tracking_reference():
    response = laws.ode_response([0.5] * 100, 1, 100, 20, 0.01)
    assert response[-1] == pytest.approx(0.5 * (1 - 11 * math.exp(-10)), abs=1e-9)


def test_effort():
    assert laws.hold_force(10, 49.05) == 49.05
    assert laws.hold_force(10, 117.72) == pytest.approx(98.1)


def test_pose():
    assert laws.pose_check(1e-9, 0, 1)["pass"]
    assert not laws.pose_check(1e-9, 0, 0)["pass"]
    assert not laws.pose_check(1e-6, 0, 1)["pass"]


def test_push():
    assert laws.push_distance(2, 1, 0.05, 0.15) == pytest.approx(1.2)


def test_carry():
    assert laws.slip(0.5, 0.5) == pytest.approx(0.0254842)
    assert laws.critical_speed(0.2, 1.1) == pytest.approx(2.077595, rel=1e-5)
    assert laws.bracket_check(2.0, 2.2, 2.1)["pass"]
    assert not laws.bracket_check(2.4, 2.5, 2.1)["pass"]


def test_probe():
    assert laws.near("travel", 0.974, 1 - laws.slip(0.5, 0.5), 0.10)["pass"]
    assert not laws.teleport_check(0.05, 1)["pass"]


def test_teleport_grades_supported_phase_only():
    point = dict(mu=0.5, commanded_velocity_mps=0.6, plate_travel_m=3,
                 payload_travel_m=-0.25, payload_supported_displacement_m=0.01)
    row, = laws._teleports([point])
    assert row["pass"]
    assert row["observed"] == pytest.approx(0.01 / 3)
    assert row["full_travel_fraction"] == pytest.approx(0.25 / 3)
    del point["payload_supported_displacement_m"]
    row, = laws._teleports([point])
    assert row["pass"] is False


def test_weld_spring_and_ramp_laws():
    assert laws.ramp_lag_mm(0.4, 1, 10000) == pytest.approx(8)
    assert laws.spring_give(100, 10000) == pytest.approx(0.0981)
    assert laws.push_backoff_mm(0.5, 1, 0.2, 0.4, 10000) == pytest.approx(0.4985)


def test_pendulum_acceleration_and_feedforward():
    low = laws.pendulum_response([2] * 500, 2, 0.4, 1/3, 1000, 36.5, 0.001)
    high = laws.pendulum_response([5] * 500, 2, 0.4, 1/3, 1000, 36.5, 0.001)
    assert high[-1] / low[-1] == pytest.approx(2.5)
    samples = laws.ode_response([0] * 100, 1, 100, 20, 0.01,
                                target_velocities=[2] * 100)
    assert samples[-1] == pytest.approx(0.4, rel=0.001)


def test_visual_thresholds_and_model_a():
    assert all(r["pass"] for r in laws.frame_checks(dict(
        mean_lum=100, nonblack_frac=0.9, channel_std=20, lum_span=50)))
    assert not all(r["pass"] for r in laws.frame_checks(dict(
        mean_lum=100, nonblack_frac=0.9, channel_std=0, lum_span=50)))
    data = dict(chassis=dict(track_pos_max_m=0, track_ang_max_deg=0, z_drift_m=0,
                             roll_max_deg=0, pitch_max_deg=0),
                bodies=[dict(name=name, settle_speed_mps=0.01) for name in (
                    "pallet", "light_a", "light_b", "medium_a", "heavy_backstop",
                    "baffle_wall", "drop_a", "drop_b", "drop_c")],
                pallet_displacement_m=1, max_abs_coord_m=10, stable=True)
    assert all(r["pass"] for r in laws.grade("#94", {}, data))
    data["pallet_displacement_m"] = 0
    assert not all(r["pass"] for r in laws.grade("#94", {}, data))


def test_viz_steady_contact_adds_cube_reaction_to_ramp_lag():
    p = dict(k=10000, t_s=3, sample_id=3000, sample_dt_s=0.001, in_contact=True,
             marker_edge_px=14, plate_edge_px=0, pixels_per_m=1700, cmd_x_m=1,
             actual_x_m=1-0.0084985)
    frame = dict(mean_lum=100, nonblack_frac=0.9, channel_std=20, lum_span=50)
    checks = laws._viz({}, dict(frames=[p], frame_checks=[frame]), "mujoco")
    assert all(r["pass"] for r in checks)

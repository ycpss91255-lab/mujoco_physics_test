from statistics import pstdev

import pytest

from src.script import exp_planar_drive


def test_jetbot_cadence_keeps_duplicate_stamps_and_wall_intervals():
    assert hasattr(exp_planar_drive, "jetbot_cadence")
    rows = [(0, 0), (4, 17_000_000), (4, 33_000_000), (12, 50_000_000)]
    result = exp_planar_drive.jetbot_cadence(rows, 240)
    assert result["delivered_sim_hz"] == pytest.approx(60)
    assert result["unique_sim_hz"] == pytest.approx(40)
    assert result["delivered_wall_hz"] == pytest.approx(60)
    assert result["wall_jitter_ms"] == pytest.approx(pstdev((17, 16, 17)))
    assert result["duplicates"] == 1
    assert result["sim_jitter_ms"] == pytest.approx(pstdev((4, 0, 8)) * 1000 / 240)


def test_jetbot_pi_uses_stamp_deltas_and_lag():
    controller = exp_planar_drive.JetbotPI(60)
    torque = controller.update(59, (0, 0))
    assert torque == pytest.approx((0, 0))
    torque = controller.update(60, (0, 0))
    assert torque == pytest.approx((0.01511833, 0.01511833))
    assert controller.update(60, (100, 100)) == torque
    assert controller.update(64, (0, 0))[0] > torque[0]


def test_jetbot_model_accepts_wheel_effort():
    path = exp_planar_drive.jetbot_model_path()
    if not path.is_file():
        pytest.skip("needs local models")
    pytest.importorskip("mujoco")
    standard, _ = exp_planar_drive.jetbot_trial(path, "internal", 60, None, realtime=False)
    assert standard["reaction_steps"] == 1
    assert max(abs(error) for error in standard["late_error_rad_s"]) < 0.25


def test_jetbot_effort_round_trip_over_dds():
    import os
    from time import monotonic, sleep

    from src.script.common.planar_ros import jetbot_dds

    if not os.getenv("ROS_DOMAIN_ID") or os.getenv("ROS_LOCALHOST_ONLY") != "1":
        pytest.skip("requires an isolated ROS domain")
    pytest.importorskip("rclpy")
    pytest.importorskip("sensor_msgs")
    controller = exp_planar_drive.JetbotPI(60)
    with jetbot_dds(60, True, controller, None) as (publish, command, arrivals):
        publish(60, (0, 0), (0, 0))
        deadline = monotonic() + 5
        while command() is None and monotonic() < deadline:
            sleep(.01)
        assert command() is not None
        assert command()[0] == 60
        assert command()[1] == pytest.approx((.01511833, .01511833))
    assert [tick for tick, _ in arrivals] == [60]

from statistics import pstdev

import pytest

from src.script import exp_planar_drive


def test_jetbot_cadence_keeps_duplicate_stamps_and_wall_intervals():
    rows = [(0, 0), (4, 17_000_000), (4, 33_000_000), (12, 50_000_000)]
    result = exp_planar_drive.jetbot_cadence(rows, 240)
    assert result["delivered_sim_hz"] == pytest.approx(60)
    assert result["unique_sim_hz"] == pytest.approx(40)
    assert result["delivered_wall_hz"] == pytest.approx(60)
    assert result["wall_jitter_ms"] == pytest.approx(pstdev((17, 16, 17)))
    assert result["duplicates"] == 1
    assert result["sim_jitter_ms"] == pytest.approx(pstdev((4, 0, 8)) * 1000 / 240)


def test_jetbot_pi_uses_stamp_deltas_and_lag():
    controller = exp_planar_drive.jetbot.JetbotPI(60)
    torque = controller.update(59, (0, 0))
    assert torque == pytest.approx((0, 0))
    torque = controller.update(60, (0, 0))
    assert torque == pytest.approx((0.01511833, 0.01511833))
    assert controller.update(60, (100, 100)) == torque
    assert controller.update(64, (0, 0))[0] > torque[0]


def test_jetbot_model_accepts_wheel_effort():
    path = exp_planar_drive.jetbot.model_path()
    if not path.is_file():
        pytest.skip("needs local models")
    pytest.importorskip("mujoco")
    standard, _ = exp_planar_drive.jetbot_trial(path, "internal", 60, None, realtime=False)
    assert standard["pre_step_rad_s"] == standard["samples"][59][1:3]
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
    controller = exp_planar_drive.jetbot.JetbotPI(60)
    with jetbot_dds(60, True, controller, None) as (publish, command, arrivals):
        publish(60, (0, 0), (0, 0))
        deadline = monotonic() + 5
        while command() is None and monotonic() < deadline:
            sleep(.01)
        assert command() is not None
        assert command()[0] == 60
        assert command()[1] == pytest.approx((.01511833, .01511833))
    assert [tick for tick, _ in arrivals] == [60]


def test_applied_effort_counts_changes_inside_the_window():
    rows = [(tick, 0, 0, left, right) for tick, (left, right) in enumerate(
        [(0, 0), (1, 0), (1, 0), (1, 2), (2, 2), (4, 4)], start=1)]

    assert exp_planar_drive.applied_effort_hz(rows, 2, 1, 2) == 1


def test_jetbot_pi_limits_and_unwinds():
    controller = exp_planar_drive.jetbot.JetbotPI(60)
    assert controller.update(60, (-1000, 1000)) == pytest.approx((.08504061, -.08504061))
    assert tuple(controller.integral) == (0, 0)


def test_240_hz_pacing_is_independent_of_video_stride(monkeypatch):
    pauses = []
    monkeypatch.setattr(exp_planar_drive, "sleep", pauses.append)
    monkeypatch.setattr(exp_planar_drive, "monotonic", lambda: 10)

    for tick in range(5):
        exp_planar_drive.pace_step(10, tick, 240)
    assert pauses == pytest.approx([i / 240 for i in range(1, 5)])


def test_jetbot_step_response_uses_both_wheels_and_first_crossings():
    rows = [(1, 0, 0), (2, 2, 0), (3, 9, 7), (4, 10, 8), (5, 13, 11)]
    assert hasattr(exp_planar_drive, "step_response")
    response = exp_planar_drive.step_response(rows, 100)
    assert response["rise_ms"] == pytest.approx(20)
    assert response["overshoot_pct"] == pytest.approx(20)
    assert exp_planar_drive.step_response(rows[:3], 100)["rise_ms"] is None


def test_jetbot_requires_local_conversion():
    from src.script.run_model_free import LOCAL_VARIANTS

    assert "exp_planar_drive --jetbot" in LOCAL_VARIANTS


def test_jetbot_run_environment(monkeypatch, tmp_path):
    import json

    monkeypatch.setenv("ROS_DOMAIN_ID", "157")
    monkeypatch.setenv("ROS_LOCALHOST_ONLY", "1")
    monkeypatch.setenv("ROS_DISTRO", "jazzy")
    monkeypatch.setenv("PHYSICS_GIT_SHA", "test")
    monkeypatch.setattr(exp_planar_drive, "engine_version", lambda: {"mujoco": "test"})
    monkeypatch.setattr(exp_planar_drive, "jetbot_trial", lambda path, name, *args, **kwargs: (
        {"case": name, "reaction_steps": 1, "cadence": {"unique_sim_hz": 240}}, None))
    monkeypatch.setattr(exp_planar_drive, "timer_phase_sweep", lambda path: {})
    (tmp_path / "model.xml").touch()
    output = tmp_path / "result.json"
    exp_planar_drive.run_jetbot(tmp_path / "model.xml", output, None, None)
    data = json.loads(output.read_text())
    assert {"domain_id", "localhost_only", "ros_distro"}.isdisjoint(data["params"])
    env = data["run_env"]
    assert env["ros_domain_id"] == 157 and env["ros_localhost_only"]
    assert env["ros_distro"] == "jazzy"
    assert env["load_1min_before"] >= 0 and env["load_1min_after"] >= 0


def test_jetbot_response_reports_sustained_settling_and_trailing_mean():
    speeds = [10] * 9 + [11, 9] + [10] * 9
    rows = [(61 + i, speed, speed) for i, speed in enumerate(speeds)]
    result = exp_planar_drive.step_response(rows, 60)
    assert "settling_ms" in result
    assert result["settling_ms"] == pytest.approx(200)
    assert result["overshoot_pct"] == pytest.approx(10)
    assert result["smoothed_overshoot_pct"] == pytest.approx(100 / 90)
    assert result["smoothed_settling_ms"] == pytest.approx(150)
    assert exp_planar_drive.step_response(rows[:10], 60)["settling_ms"] is None


def test_jetbot_matches_intermediate_physics_cadence():
    assert ("external_step_120", 120, None) in exp_planar_drive.JETBOT_CASES


def test_timer_phase_sweep_summarizes_each_trial(monkeypatch):
    offsets = []

    def trial(path, name, hz, timer, *, phase_steps):
        assert (name, hz, timer) == ("external_timer_60", 240, 60)
        offsets.append(phase_steps)
        return dict(first_effort_steps=len(offsets), reaction_steps=len(offsets) + 1,
                    median_feedback_to_integrated_steps=1, rise_ms=235, overshoot_pct=43), None

    monkeypatch.setattr(exp_planar_drive, "jetbot_trial", trial)
    assert hasattr(exp_planar_drive, "timer_phase_sweep")
    sweep = exp_planar_drive.timer_phase_sweep(None)
    assert offsets == [.5, 1.5, 2.5, 3.5] * 2
    assert [row["phase_steps"] for row in sweep["trials"]] == offsets
    assert sweep["summary"]["first_effort_steps"] == {"min": 1, "median": 4.5, "max": 8}
    assert sweep["summary"]["reaction_steps"] == {"min": 2, "median": 5.5, "max": 9}

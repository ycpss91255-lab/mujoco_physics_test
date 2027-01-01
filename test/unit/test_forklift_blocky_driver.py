import pytest

from src.script import exp_forklift_blocky_driver as driver


def test_command_cycle_matches_carry_and_withdrawal_distances():
    commands = list(driver.commands())
    assert len(commands) == 32 * 60
    carry = [command for command in commands if command.phase == "carry"]
    assert len(carry) == 8 * 60
    assert sum(command.twist[0] / 60 for command in carry) == pytest.approx(-2)
    assert {command.lift for command in carry} == {0.4}
    assert commands[-1].phase == "settle"
    assert commands[-1].lift == 0


def test_driver_requires_local_conversion(monkeypatch, tmp_path, capsys):
    monkeypatch.setenv("ISAAC_TEST_MODELS", str(tmp_path))
    output = tmp_path / "166.json"
    assert driver.main(["--out", str(output)]) == 77
    assert "needs local models" in capsys.readouterr().out
    assert not output.exists()


def test_staged_model_carries_and_releases_pallet():
    path = driver.model_path()
    if not path.is_file():
        pytest.skip("needs local models (forklift_blocky conversion)")
    pytest.importorskip("mujoco")
    measurements, checks = driver.trial(path, lambda twist, lift: (twist, lift))
    assert all(check["pass"] for check in checks), checks
    assert measurements["carry_peak_slip_m"] < 0.02
    assert measurements["final_placement_error_m"] < 0.03


def test_driver_separates_ros_environment(monkeypatch, tmp_path):
    import json
    from contextlib import nullcontext

    path = tmp_path / "scene.xml"
    path.touch()
    monkeypatch.setattr(driver, "model_path", lambda: path)
    monkeypatch.setattr(driver, "ros_commands", nullcontext)
    monkeypatch.setattr(driver, "engine_version", lambda: {"mujoco": "test"})
    monkeypatch.setattr(driver, "trial", lambda *args: ({}, [{"id": "carry", "pass": True}]))
    monkeypatch.setenv("ROS_DOMAIN_ID", driver.DOMAIN)
    monkeypatch.setenv("ROS_LOCALHOST_ONLY", "1")
    monkeypatch.setenv("ROS_AUTOMATIC_DISCOVERY_RANGE", "SUBNET")
    monkeypatch.setenv("ROS_DISTRO", "jazzy")
    output = tmp_path / "166.json"
    assert driver.main(["--out", str(output)]) == 0
    data = json.loads(output.read_text())
    assert not {"ros_domain_id", "ros_localhost_only"} & data["params"].keys()
    assert data["run_env"]["ros_domain_id"] == int(driver.DOMAIN)
    assert data["run_env"]["ros_localhost_only"] is True
    assert data["run_env"]["ros_automatic_discovery_range"] == "LOCALHOST"
    assert data["run_env"]["ros_distro"] == "jazzy"


def test_approach_rejects_stopping_short():
    samples = [
        dict(phase=phase, pallet_m=[0, 0, 0], grounded=True, tip_overlap_m=-0.2,
             lift_m=0, lift_command_m=0, pallet_in_fork_m=[0, 0, 0],
             pallet_in_fork_rotation=[1, 0, 0, 0, 1, 0, 0, 0, 1],
             fork_support=0, pallet_speed_mps=0, pallet_yaw_deg=0)
        for phase, *_ in driver.SEGMENTS
    ]
    _, checks = driver.summarize(samples, [0, 0, 0], [0, 0])
    assert not next(check["pass"] for check in checks if check["id"] == "approach")

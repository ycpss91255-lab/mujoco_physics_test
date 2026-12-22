import math
import os
import subprocess
import sys

import pytest


def test_tb3_open_loop_schedule_and_missing_models(tmp_path):
    cli = [sys.executable, "-m", "src.script.exp_tb3_open_loop", "--out", str(tmp_path / "out.json")]
    completed = subprocess.run(cli, env={**os.environ, "ISAAC_TEST_MODELS": str(tmp_path)},
                               capture_output=True, text=True)
    assert completed.returncode == 2, completed.stderr
    assert "needs local models" in completed.stderr
    assert not (tmp_path / "out.json").exists()

    from src.script.exp_tb3_open_loop import FPS, RADIUS, TRACK, schedule

    straight = schedule("straight")
    square = schedule("square")
    assert len(straight) == 1
    assert len(square) == 24
    assert square == (straight + square[1:2]) * 12
    ticks, left, right = straight[0]
    assert left == right
    assert RADIUS * left * ticks / FPS == pytest.approx(1.0)
    ticks, left, right = square[1]
    assert left == -right
    assert RADIUS * (right - left) / TRACK * ticks / FPS == pytest.approx(math.pi / 2)


def test_tb3_open_loop_local_models():
    from src.script.exp_tb3_open_loop import model_path, trial

    if os.environ.get("GITHUB_ACTIONS") == "true":
        pytest.skip("needs local models")
    try:
        path = model_path()
    except FileNotFoundError as error:
        pytest.skip(f"needs local models: {error}")
    pytest.importorskip("mujoco")
    for route in ("straight", "square"):
        first, trace = trial(path, "Newton", 1, 10, route)
        second, _ = trial(path, "Newton", 1, 10, route)
        assert first["state_sha256"] == second["state_sha256"]
        assert first["path_m"] > (0.9 if route == "straight" else 10)
        assert first["wheel_contact_samples"] > 0
        assert trace[-1][0] == first["command_duration_s"]


def test_tb3_open_loop_records_a_clock_reset(monkeypatch):
    from src.script.exp_tb3_open_loop import model_path, trial

    if os.environ.get("GITHUB_ACTIONS") == "true":
        pytest.skip("needs local models")
    try:
        path = model_path()
    except FileNotFoundError as error:
        pytest.skip(f"needs local models: {error}")
    mujoco = pytest.importorskip("mujoco")
    step = mujoco.mj_step

    def reset_during_command(model, data, *, nstep):
        step(model, data, nstep=nstep)
        if nstep == 10:
            data.time = 0

    monkeypatch.setattr(mujoco, "mj_step", reset_during_command)
    try:
        run, trace = trial(path, "Newton", 1, 10, "straight")
    except RuntimeError as error:
        pytest.fail(f"Clock reset did not produce a sweep record: {error}")
    assert run["invalid_state_tick"] == 1
    assert run["endpoint_error_mm"] is None
    assert len(trace) == 1


def test_tb3_open_loop_retains_short_motion_cases(tmp_path, monkeypatch):
    import json

    from src.script import exp_tb3_open_loop as sweep

    model = tmp_path / "sphere.xml"
    model.touch()
    output = tmp_path / "result.json"
    monkeypatch.setattr(sys, "argv", ["sweep", "--out", str(output)])
    monkeypatch.setenv("PHYSICS_GIT_SHA", "test")
    monkeypatch.setattr(sweep, "SOLVERS", ("Newton",))
    monkeypatch.setattr(sweep, "SUBSTEPS", (10,))
    monkeypatch.setattr(sweep, "model_path", lambda: model)
    monkeypatch.setattr(sweep, "engine_version", lambda: {"mujoco": "test"})

    def fake_trial(path, solver, damping, substeps, route, capture):
        return {
            "damping_usd_per_degree": damping, "substeps": substeps,
            "path_m": 1 if damping == 1 else 0.37, "wheel_contact_samples": 3,
            "invalid_state_tick": None, "endpoint_xy_m": [0, 0], "endpoint_error_mm": 0,
            "state_sha256": "test",
        }, [[0]]

    monkeypatch.setattr(sweep, "trial", fake_trial)
    assert sweep.main() == 0
    payload = json.loads(output.read_text())
    assert payload["run_env"]["mujoco"] == "test"
    assert any(case["runs"][0]["path_m"] == 0.37 for case in payload["measurements"]["cases"])

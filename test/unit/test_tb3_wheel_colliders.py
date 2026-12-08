import os
import subprocess
import sys

import pytest


def test_tb3_wheel_sweep_cli(tmp_path):
    completed = subprocess.run(
        [sys.executable, "-m", "src.script.exp_tb3_wheel_colliders", "--help"],
        capture_output=True,
        text=True,
    )
    assert completed.returncode == 0, completed.stderr
    assert "--out" in completed.stdout

    output = tmp_path / "result.json"
    missing = subprocess.run(
        [sys.executable, "-m", "src.script.exp_tb3_wheel_colliders", "--out", str(output)],
        env={**os.environ, "ISAAC_TEST_MODELS": str(tmp_path)},
        capture_output=True,
        text=True,
    )
    assert missing.returncode == 2
    assert "needs local models" in missing.stderr
    assert not output.exists()


def test_tb3_wheel_sweep_local_models():
    from src.script.exp_tb3_wheel_colliders import CASES, load_cases, trial

    if os.environ.get("GITHUB_ACTIONS") == "true":
        pytest.skip("needs local models")
    try:
        models = load_cases()
    except FileNotFoundError as error:
        pytest.skip(f"needs local models: {error}")
    pytest.importorskip("mujoco")
    for solver, shape in CASES:
        row, _ = trial(models[shape], solver, shape)
        assert row["wheel_contact_samples"] > 0
        assert row["distance_m"] == pytest.approx(1.65, abs=0.04)
        assert row["wheel_speed_qd_tail_mean"] == pytest.approx([5, 5], abs=0.05)

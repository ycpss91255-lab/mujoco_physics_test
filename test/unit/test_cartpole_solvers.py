import os
import subprocess
import sys

import pytest


def test_cartpole_reports_missing_local_models(tmp_path):
    result = subprocess.run(
        [sys.executable, "-m", "src.script.exp_cartpole_solvers", "--out", str(tmp_path / "out.json")],
        env={**os.environ, "ISAAC_TEST_MODELS": str(tmp_path)},
        capture_output=True,
        text=True,
        check=False,
    )
    assert "needs local models" in result.stderr
    assert "upstream/newton/cartpole_mjc.usda" in result.stderr
    assert result.returncode != 0


def test_pinned_cartpole_solver_sweep_when_requested():
    if os.environ.get("RUN_PINNED_CARTPOLE") != "1":
        pytest.skip("needs local models (set RUN_PINNED_CARTPOLE=1 on the model host)")

    from src.script.exp_cartpole_solvers import SOLVERS, run

    result = run()
    assert result["pass"]
    runs = result["measurements"]["runs"]
    assert [row["solver"] for row in runs] == list(SOLVERS)
    for row in runs:
        assert row["physics_steps"] == 1000
        assert row["simulation_seconds"] == pytest.approx(10)
        assert row["samples"] == row["physics_steps"]
        assert row["nonfinite_samples"] == 0
        assert row["max_hinge_travel_rad"] > 0.01
        assert row["trajectory"][0] == [0, 0.2, 0]


def test_cartpole_checks_staged_source_before_loading_conversion(tmp_path, monkeypatch):
    from src.script.exp_cartpole_solvers import model_paths

    monkeypatch.setenv("ISAAC_TEST_MODELS", str(tmp_path))
    source = tmp_path / "upstream/newton/cartpole_mjc.usda"
    converted = tmp_path / "tmp/mujoco_physics_test-105/cartpole_mjc.xml"
    for path in (source, converted):
        path.parent.mkdir(parents=True)
        path.touch()
    with pytest.raises(ValueError, match="SHA-256"):
        model_paths()

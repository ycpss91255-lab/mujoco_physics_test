import subprocess
import sys

import pytest


def test_cli_reports_missing_local_models(tmp_path, monkeypatch):
    monkeypatch.setenv("ISAAC_TEST_MODELS", str(tmp_path))
    output = tmp_path / "result.json"
    process = subprocess.run(
        [sys.executable, "-m", "src.script.exp_pallet_entry_map", "--out", str(output)],
        capture_output=True,
        text=True,
    )
    assert "needs local models" in process.stderr
    assert process.returncode != 0
    assert not output.exists()


def test_archived_ray_grid():
    from src.script.exp_pallet_entry_map import sample_grid

    origins = []

    def distance(origin):
        origins.append(origin)
        return [0.895, 1.095, 3.5, 3.501, -1.0][(len(origins) - 1) % 5]

    result = sample_grid(distance)

    assert len(origins) == 221
    assert origins[0] == (-1.5, -0.4, 0.13)
    assert origins[16] == (-1.5, 0.4, 0.13)
    assert origins[-1] == (-1.5, 0.4, 0.01)
    assert result["grid_hit_x"][0][:5] == [-0.605, -0.405, 2.0, None, None]
    assert result["ascii_map_top_to_bottom"][0][:5] == "#...."


def test_staged_pallet_entry_map():
    from src.script.exp_pallet_entry_map import VARIANTS, measure, model_paths

    try:
        paths = model_paths()
    except FileNotFoundError as error:
        pytest.skip(str(error))
    result = measure(paths)
    assert tuple(result["variants"]) == VARIANTS
    for variant in ("boundingCube", "convexHull"):
        rows = result["variants"][variant]["ascii_map_top_to_bottom"]
        assert all(row[1:-1] == "#" * 15 for row in rows)
    rows = result["variants"]["convexDecomposition"]["ascii_map_top_to_bottom"]
    assert any(row[5] == row[11] == "." and row[8] == "#" for row in rows)


def test_pallet_run_env(monkeypatch):
    mujoco = pytest.importorskip("mujoco")
    from src.script.exp_pallet_entry_map import measure

    monkeypatch.setenv("PHYSICS_IMAGE", "sim")
    result = measure({})
    assert "mujoco_version" not in result
    assert result["run_env"]["mujoco"] == mujoco.__version__
    assert result["run_env"]["image"] == "sim"
    assert result["run_env"]["renderer"] == "none (CPU mj_ray)"

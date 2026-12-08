import os

import pytest

from src.script import exp_urdf_mesh_collision as experiment


def test_entry_grid_uses_isaac_clearance_threshold():
    rows, count = experiment.classify_entry([[0.895, 1.094, 1.095, 3.5]])
    assert rows == ["##.."]
    assert count == 2


def test_staged_pallet_urdf_compiles_to_one_hull_and_closes_entries():
    directory = experiment.models_directory()
    if os.environ.get("GITHUB_ACTIONS") == "true" or not (
        directory / "converted/mujoco/urdf-mesh-collision/pallet.urdf"
    ).is_file():
        pytest.skip("needs local models: staged NVIDIA pallet and exported URDF")
    payload = experiment.run(directory)
    measured = payload["measurements"]
    assert measured["exported_obj"] == {"verts": 192, "faces": 164}
    assert [geom["type"] for geom in measured["collision_geoms"]] == ["mesh"]
    assert measured["collision_geoms"][0]["hull_faces"] > 0
    assert measured["entry_map_ascii"] == ["#" * 17] * 13
    assert payload["pass"]

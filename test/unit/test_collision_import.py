import os

import pytest


def test_urdf_import_preserves_three_analytic_boxes():
    if os.environ.get("GITHUB_ACTIONS") == "true":
        pytest.skip("needs local models: archived three-box URDF")
    pytest.importorskip("mujoco")
    from src.script.exp_collision_import import fixture_path, measure

    path = fixture_path()
    if not path.is_file():
        pytest.skip("needs local models: archived three-box URDF")

    result = measure(path)
    assert result.get("import_settings") == {"fusestatic": False}
    assert result.get("default_import") == {
        "n_bodies": 1,
        "n_colliders": 3,
        "collider_owners": ["world"],
    }
    assert result["n_colliders"] == 3
    assert result["n_mesh_assets"] == 0
    assert {row["name"] for row in result["colliders"]} == {"cb_a", "cb_b", "cb_c"}
    for row in result["colliders"]:
        assert row["geom_type"] == "box"
        assert row["body"] == "base_link"
        assert row["world_center_m"] == pytest.approx(row["authored_center_m"])
        assert row["size_m"] == pytest.approx(row["authored_size_m"])

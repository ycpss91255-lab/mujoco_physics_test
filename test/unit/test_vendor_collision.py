import pytest


def test_vendor_inventory_requires_a_complete_external_set(monkeypatch, tmp_path):
    from src.script import exp_vendor_collision

    monkeypatch.setenv("ISAAC_TEST_MODELS", str(tmp_path))
    with pytest.raises(FileNotFoundError, match="needs local models"):
        exp_vendor_collision.bundle_path()


def test_counts_faces_and_recovers_world_mesh_bounds():
    mujoco = pytest.importorskip("mujoco")
    from src.script import exp_vendor_collision

    model = mujoco.MjModel.from_xml_string("""
        <mujoco><asset><mesh name="tetra" vertex="0 0 0 1 0 0 0 1 0 0 0 1"
                            face="0 2 1 0 1 3 1 2 3 2 0 3"/></asset>
            <worldbody><geom name="visual_0" type="mesh" mesh="tetra" pos="1 2 3"
                             contype="0" conaffinity="0"/></worldbody>
        </mujoco>
    """)
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)
    face_count, minimum, maximum = exp_vendor_collision.mesh_geometry(model, data, "visual_0")
    assert face_count == 4
    assert minimum == pytest.approx([1, 2, 3])
    assert maximum == pytest.approx([2, 3, 4])


def test_vendor_inventory_records_run_environment(monkeypatch, tmp_path):
    import json
    import sys
    from types import SimpleNamespace

    from src.script import exp_vendor_collision

    output = tmp_path / "inventory.json"
    monkeypatch.setitem(sys.modules, "mujoco", SimpleNamespace(__version__="3.12.0"))
    monkeypatch.setattr(sys, "argv", ["inventory", "--out", str(output)])
    monkeypatch.setattr(exp_vendor_collision, "bundle_path", lambda: tmp_path)
    monkeypatch.setattr(exp_vendor_collision, "inventory",
                        lambda directory, name: {"asset": name, "source_triangles": 4, "total_triangles": 4})
    monkeypatch.setenv("PHYSICS_IMAGE", "sim")
    monkeypatch.setenv("PHYSICS_GIT_SHA", "test")
    exp_vendor_collision.main()
    data = json.loads(output.read_text())
    assert "version" not in data
    assert data.get("schema") == "physics_test.result.v1"
    assert len(data["measurements"]["assets"]) == len(exp_vendor_collision.ASSETS)
    assert data["pass"]
    assert data["run_env"]["mujoco"] == "3.12.0"
    assert data["run_env"]["image"] == "sim"
    assert data["run_env"]["renderer"]


def test_local_vendor_bundle():
    from src.script import exp_vendor_collision

    try:
        directory = exp_vendor_collision.bundle_path()
    except FileNotFoundError as error:
        pytest.skip(str(error))
    import json

    for name in exp_vendor_collision.ASSETS:
        metadata = json.loads((directory / f"{name}.json").read_text())
        assert metadata["source"] == f"{name}.usd"
        assert metadata["meshes"]


def test_collider_world_bounds_and_archived_difference(tmp_path):
    import json

    pytest.importorskip("mujoco")
    from src.script.exp_vendor_collision import inventory

    (tmp_path / "o3dyn_pallet.xml").write_text("""
        <mujoco><asset><mesh name="tetra" vertex="0 0 0 1 0 0 0 1 0 0 0 1"/></asset>
          <worldbody>
            <geom name="visual" type="mesh" mesh="tetra" pos="10 10 10" contype="0" conaffinity="0"/>
            <geom name="left" type="mesh" mesh="tetra" pos="-2 1 1"/>
            <geom name="right" type="mesh" mesh="tetra" pos="3 2 1"/>
            <geom name="box" type="box" pos="2 3 4" size="1 2 3" euler="0 0 90"/>
            <geom name="floor" type="plane" pos="0 0 -1" size="0 0 .1"/>
          </worldbody>
        </mujoco>
    """)
    (tmp_path / "o3dyn_pallet.json").write_text(json.dumps({
        "source": "o3dyn_pallet.usd", "source_sha256": "fixture",
        "meshes": [dict(target_geometry="visual", include_in_bounds=True, source_triangles=4)],
        "colliders": [
            dict(source_type="Mesh", source_approximation="convexDecomposition", target_geometries=["left", "right"]),
            dict(source_type="Cube", source_approximation=None, target_geometries=["box"]),
            dict(source_type="Plane", source_approximation=None, target_geometries=["floor"]),
        ],
    }))
    wood, box, plane = inventory(tmp_path, "o3dyn_pallet")["colliders"]
    assert "world_bbox_m" in wood
    assert wood["world_bbox_m"]["min"] == pytest.approx([-2, 1, 1])
    assert wood["world_bbox_m"]["max"] == pytest.approx([4, 3, 2])
    delta = wood["mujoco_minus_isaac_m"]
    assert delta["min"] == pytest.approx([-1.4, 1.3978, .9982])
    assert delta["max"] == pytest.approx([3.4, 2.6022, 1.8577])
    assert delta["size"] == pytest.approx([4.8, 1.2044, .8595])
    assert box["world_bbox_m"]["min"] == pytest.approx([0, 2, 1], abs=1e-12)
    assert box["world_bbox_m"]["max"] == pytest.approx([4, 4, 7])
    assert plane["world_bbox_m"] == dict(min=[None, None, -1], max=[None, None, -1], size=[None, None, 0])

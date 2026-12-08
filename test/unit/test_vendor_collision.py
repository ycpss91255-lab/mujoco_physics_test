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

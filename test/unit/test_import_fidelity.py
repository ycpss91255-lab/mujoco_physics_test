import pytest


def test_urdf_import_preserves_mass_inertia_and_world_offset():
    pytest.importorskip("mujoco")
    from src.script.exp_import_fidelity import measure

    result = measure()["observed"]
    assert result["mass_kg"] == pytest.approx(7.5)
    assert result["diagonal_inertia_kg_m2"] == pytest.approx([0.021, 0.034, 0.047])
    assert result["collision_center_world_m"] == pytest.approx([0.3, -0.2, 0.65])
    assert result["collision_size_m"] == pytest.approx([0.2, 0.3, 0.4])

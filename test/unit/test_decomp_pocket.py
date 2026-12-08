import pytest


def test_decomposition_preserves_the_slot_and_single_hull_blocks_it():
    pytest.importorskip("mujoco")
    pytest.importorskip("vhacdx")
    from src.script.exp_decomp_pocket import measure

    result = measure()
    hull, limit8, limit64 = result["lanes"]
    assert len(result["samples"]) == 210
    assert hull["probe_final_z_m"] == pytest.approx(0.75, abs=0.015)
    assert not hull["entered_pocket"]
    for row, cap in ((limit8, 8), (limit64, 64)):
        assert 2 <= row["convex_hulls"] <= cap
        assert row["entered_pocket"]
        assert row["probe_final_z_m"] == pytest.approx(0.45, abs=0.03)

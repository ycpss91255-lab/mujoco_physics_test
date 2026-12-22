import json
from pathlib import Path

import pytest


def test_pocket_height_budget_and_static_control():
    path = Path(__file__).parents[1] / "results"
    rows = json.loads((path / "decomp-rest-gap.json").read_text())["lanes"]
    reference = json.loads((path / "decomp-pocket.json").read_text())["lanes"]
    assert len(rows) == 4
    for row, original in zip(rows[:3], reference, strict=True):
        assert row["lane"] == original["lane"]
        assert row["center_mm"] == pytest.approx(original["probe_final_z_m"] * 1000)
        assert sum(row["terms_mm"].values()) == pytest.approx(row["center_mm"] - row["isaac_mm"])
        assert row["contacts"]
        assert sum(c["vertical_N"] for c in row["contacts"]) == pytest.approx(9.81, abs=.001)
        depth = max(c["depth_mm"] / c["normal_z"] for c in row["contacts"])
        assert row["terms_mm"]["contact"] == pytest.approx(-depth)
        assert row["level_top_mm"] + 150 + row["terms_mm"]["pose"] == pytest.approx(
            max(s["posed_mm"] for s in row["supports"].values() if s["posed_mm"] is not None))
    box = rows[-1]
    assert box["lane"] == "analytic_box"
    assert box["predicted_depth_mm"] == pytest.approx(450 - box["center_mm"], abs=1e-5)


def test_support_clips_sloping_hull_to_probe_footprint():
    np = pytest.importorskip("numpy")
    pytest.importorskip("mujoco")
    pytest.importorskip("scipy")
    from src.script.exp_decomp_rest_gap import support_height

    wedge = np.array([[x, y, z] for x in (0, 1) for y in (-1, 1) for z in (-1, x)])
    footprint = np.array([[x, y, -.15] for x in (-.15, .15) for y in (-.2, .2)])
    assert support_height(wedge, footprint) == pytest.approx(300)
    assert support_height(wedge + [2, 0, 0], footprint) is None

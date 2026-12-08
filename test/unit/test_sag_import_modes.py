import pytest


def test_both_import_modes_match_static_sag_law():
    pytest.importorskip("mujoco")
    from src.script import exp_sag_import_modes as sag

    for scene in ("urdf", "mjcf"):
        model = sag.make_spec(scene).compile()
        result, frames = sag.measure_headless(model)
        assert len(frames) == 400
        assert result["droop_mm"] == pytest.approx(0.981, abs=1e-6)
        assert result["drift_mm"] < 1e-6


def test_stream_lane_receives_each_physics_step():
    pytest.importorskip("mujoco")
    pytest.importorskip("mjviz")
    from src.script import exp_sag_import_modes as sag

    result, frames = sag.measure_stream("urdf", realtime=False)
    assert result["frames_received"] == 400
    assert result["droop_mm"] == pytest.approx(0.981, abs=1e-6)
    assert frames[0][0] == pytest.approx(1 / 60)
    assert frames[-1][0] == pytest.approx(400 / 60)

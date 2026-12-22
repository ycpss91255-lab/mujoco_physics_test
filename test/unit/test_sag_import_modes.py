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


def test_stream_video_keeps_the_lift_inside_the_visible_frame(monkeypatch, tmp_path):
    import os
    from contextlib import contextmanager

    if os.environ.get("MUJOCO_GL") != "egl":
        pytest.skip("needs EGL capture")
    pytest.importorskip("mujoco")
    pytest.importorskip("PIL")
    import numpy as np
    from src.script import exp_sag_import_modes as sag
    from tools import record_law_videos as recorder

    @contextmanager
    def capture(*_):
        yield lambda _: None

    def check_visible(image, *_):
        pixels = np.asarray(image)
        object_rows = np.where(pixels[:, :, 2] > 12)[0]
        assert object_rows.min() >= 68
        assert object_rows.max() < image.height - 38
        return image

    monkeypatch.setattr(recorder, "encoder", capture)
    monkeypatch.setattr(recorder, "hud", check_visible)
    sag.render_video(tmp_path / "test.mp4", [("urdf", [(0.067, 0.3143)])])

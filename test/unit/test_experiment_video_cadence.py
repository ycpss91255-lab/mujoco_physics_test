import pytest


def test_experiment_videos_render_one_frame_per_sixtieth_of_a_second(monkeypatch):
    mujoco = pytest.importorskip("mujoco")
    image = pytest.importorskip("PIL.Image")
    from src.script import exp_drive_precision_load, exp_planar_drive
    from tools import record_law_videos

    class Renderer:
        def __init__(self, *args, **kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def update_scene(self, data, **kwargs):
            pass

        def render(self):
            return None

    monkeypatch.setattr(mujoco, "Renderer", Renderer)
    monkeypatch.setattr(image, "fromarray", lambda _: image.new("RGB", (1, 1)))
    monkeypatch.setattr(record_law_videos, "hud", lambda frame, *args: frame)
    planar, load = [], []
    exp_planar_drive.trial("world_translation", False, [(1, (0.5, 0, 0))], planar.append)
    exp_drive_precision_load.trial(1e5, load.append)
    assert (len(planar), len(load)) == (60, 180)

import pytest


def test_requires_external_converted_fixture(monkeypatch, tmp_path):
    from src.script import exp_proto_sag

    monkeypatch.setenv("ISAAC_TEST_MODELS", str(tmp_path))
    with pytest.raises(FileNotFoundError, match="needs local models"):
        exp_proto_sag.fixture_path()


def test_measures_final_position_and_last_second_drift():
    from src.script import exp_proto_sag

    positions = [0.19] * 240 + [0.299] * 59 + [0.29902]
    result = exp_proto_sag.settled_metrics(positions, 0.3)
    assert result["droop_mm"] == pytest.approx(0.98)
    assert result["drift_mm"] == pytest.approx(0.02)


def test_prototype_video_keeps_the_lift_inside_the_visible_frame(monkeypatch, tmp_path):
    import os
    from contextlib import contextmanager
    from src.script import exp_proto_sag

    try:
        fixture = exp_proto_sag.fixture_path()
    except FileNotFoundError as error:
        pytest.skip(str(error))

    if os.environ.get("MUJOCO_GL") != "egl":
        pytest.skip("needs EGL capture")
    mujoco = pytest.importorskip("mujoco")
    pytest.importorskip("PIL")
    import numpy as np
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
    model = mujoco.MjModel.from_xml_path(str(fixture))
    exp_proto_sag.render_video(tmp_path / "test.mp4", model, [{"actual_m": 0.3143, "t_s": 0.067}])


def test_proto_environment_is_separate(monkeypatch):
    from src.script import exp_proto_sag

    monkeypatch.setenv("PHYSICS_GPU", "gpu")
    monkeypatch.setenv("PHYSICS_IMAGE", "image")
    monkeypatch.setenv("PHYSICS_RENDERER", "renderer")
    payload = exp_proto_sag.trial_result("3.12", {}, [{"actual_m": 0.299}])
    assert "mujoco_version" not in payload
    assert dict(mujoco="3.12", gpu="gpu", renderer="renderer", image="image").items() <= payload["run_env"].items()

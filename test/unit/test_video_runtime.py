import os
import subprocess
import sys
from types import SimpleNamespace

import pytest


def test_planar_video_encodes_all_frames_at_60_fps(tmp_path):
    pytest.importorskip("mujoco", reason="MuJoCo is required to render the planar video")
    from imageio_ffmpeg import read_frames

    video = tmp_path / "planar.mp4"
    code = """
from src.script import exp_planar_drive

exp_planar_drive.CASES = {
    name: (body_frame, tuple((0.1, twist) for _, twist in segments))
    for name, (body_frame, segments) in exp_planar_drive.CASES.items()
}
raise SystemExit(exp_planar_drive.main())
"""
    subprocess.run(
        [sys.executable, "-c", code, "--out", str(tmp_path / "planar.json"), "--video", str(video)],
        env=os.environ | {"MUJOCO_GL": "egl"},
        check=True,
    )
    frames = read_frames(str(video))
    try:
        metadata = next(frames)
        assert metadata["codec"] == "h264"
        assert metadata["fps"] == 60
        assert sum(1 for _ in frames) == 12
    finally:
        frames.close()


@pytest.mark.parametrize(("module", "package"), [("imageio_ffmpeg", "imageio-ffmpeg"), ("PIL", "Pillow")])
def test_video_encoder_reports_missing_package(monkeypatch, tmp_path, module, package):
    from tools.record_law_videos import encoder

    if module == "PIL":
        monkeypatch.setitem(sys.modules, "imageio_ffmpeg", SimpleNamespace(write_frames=None))
    monkeypatch.setitem(sys.modules, module, None)
    video = tmp_path / "missing.mp4"
    with pytest.raises(SystemExit, match=rf"Video requires {package}.*script/ci"):
        with encoder(video, (16, 16)):
            pass
    assert not video.exists()

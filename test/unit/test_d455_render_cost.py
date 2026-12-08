import pytest

from src.script import exp_d455_render_cost as bench


def test_capture_schedule_delivers_thirty_frames_in_sixty_ticks():
    assert [frame for frame in range(60) if bench.capture_due(frame)] == list(range(0, 60, 2))


def test_capture_delivery_and_change_are_separate_rates():
    assert bench.summarize_stream(["a", "a", "b", "a"], 0.5) == {
        "captures": 4,
        "capture_hz": 8,
        "distinct_captures": 3,
        "distinct_hz": 6,
    }


def test_staged_depth_and_rgb_images():
    path = bench.profile_path()
    if not path.is_file():
        pytest.skip("needs local models: staged D455 camera_bench.py")
    pytest.importorskip("mujoco")
    profile = bench.load_profile(path)
    assert [(s.width, s.height, s.hfov, s.vfov, s.near, s.far) for s in profile] == [
        (1280, 720, 87, 58, .6, 6), (1280, 800, 90, 65, .1, 20),
    ]
    centers = []
    shapes = []

    def capture(frame, outputs, hashes):
        depth, rgb = outputs
        centers.append(float(depth[360, 640]))
        shapes.append((depth.shape, rgb.shape))

    baseline = bench.run(profile, 0, "depth-rgb", 0, 2)
    assert baseline["streams"] == []
    assert baseline["mean_render_ms_per_app_frame"] == 0
    moving = bench.run(profile, 1, "depth-rgb", 0, 4, capture=capture)
    static = bench.run(profile, 1, "depth-rgb", 0, 4, moving=False)
    assert shapes == [((720, 1280), (800, 1280, 3))] * 4
    assert centers == pytest.approx([3, 3, 3.004, 3.004], abs=1e-5)
    assert [stream["distinct_captures"] for stream in moving["streams"]] == [2, 2]
    assert [stream["distinct_captures"] for stream in static["streams"]] == [1, 1]

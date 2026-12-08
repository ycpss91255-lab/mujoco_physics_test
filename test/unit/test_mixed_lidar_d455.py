import importlib.util

import pytest


def test_mixed_schedule_completes_scans_alongside_camera_reads():
    module = importlib.util.find_spec("src.script.exp_mixed_lidar_d455")
    assert module is not None, "Mixed sensor benchmark entry point is missing"
    bench = importlib.import_module(module.name)

    assert [bench.frame_plan(frame, 1810, 6) for frame in range(6)] == [
        (slice(0, 301), True, False),
        (slice(301, 603), False, False),
        (slice(603, 905), True, False),
        (slice(905, 1206), False, False),
        (slice(1206, 1508), True, False),
        (slice(1508, 1810), False, True),
    ]


@pytest.mark.parametrize("pairs", [1, 4])
def test_mixed_delivers_each_sensor(pairs, monkeypatch):
    from src.script import exp_d455_render_cost as camera
    from src.script import exp_mixed_lidar_d455 as bench
    from src.script import exp_vlp16_lidar_cost as lidar

    if not lidar.profile_path().is_file() or not camera.profile_path().is_file():
        pytest.skip("needs local models: VLP-16 and D455 profiles under ISAAC_TEST_MODELS")
    pytest.importorskip("mujoco")
    monkeypatch.setenv("MUJOCO_GL", "egl")
    result = bench.run(pairs, 0, 12, settle=0)
    assert len(result["streams"]) == 2 * pairs
    assert len(result["lidar_streams"]) == pairs
    assert all(stream["distinct_captures"] == 6 for stream in result["streams"])
    assert all(stream["distinct_scans"] == 2 for stream in result["lidar_streams"])
    assert all(scan["hits"] for stream in result["lidar_streams"] for scan in stream["scans"])
    assert result["active_cpu_ms_per_frame"] > 0

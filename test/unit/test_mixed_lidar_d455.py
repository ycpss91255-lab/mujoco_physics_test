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
    from src.script import mixed_camera as camera
    from src.script import exp_mixed_lidar_d455 as bench
    from src.script import mixed_lidar as lidar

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


def test_mixed_uses_absolute_deadlines():
    from src.script import mixed_camera as bench

    assert hasattr(bench, "remaining_ns"), "Missing absolute tick deadline"
    assert bench.remaining_ns(0, 1, 21_000_000) == 0
    assert bench.remaining_ns(0, 2, 22_000_000) == pytest.approx(11_333_333)


def test_mixed_rss_chart_uses_maximum(tmp_path, monkeypatch):
    import json
    from tools import mixed_lidar_d455_evidence as evidence

    charts = {}
    monkeypatch.setattr(evidence, "render", lambda chart, *_: charts.update({chart.name: chart}))
    for pairs in (1, 4):
        for rss in (100, 102, 111):
            run = dict(pairs=pairs, peak_rss_mib=rss, app_wall_hz=60, active_cpu_ms_per_frame=2,
                       run_env={"host": "local", "load_1min_before": rss, "load_1min_after": rss + 1}, process_cpu_cores=0.5,
                       wall_s=0.04, samples=[[0, 17000000, []], [20000000, 19000000, []]],
                       lidar_profile={"scan_hz": 10},
                       lidar_streams=[dict(distinct_wall_hz=10, scan_wall_hz=10, distinct_scans=1)],
                       streams=[dict(kind=k, distinct_hz=30, capture_hz=30, distinct_captures=3)
                                for k in ("depth", "rgb")])
            (tmp_path / f"run-{pairs}-{rss}.json").write_text(json.dumps(run))
    evidence.summarize(tmp_path, tmp_path / "summary.json", tmp_path)
    assert charts["rss"].series[0].y == (111, 111)
    summary = json.loads((tmp_path / "summary.json").read_text())
    assert summary.get("run_env") == {"host": "local", "load_1min_before": 100, "load_1min_after": 112}
    assert all("run_env" not in run for run in summary["runs"])
    row = summary["medians"][0]
    assert row["process_cpu_pct"] == 50
    assert row["paced_ms"]["p50"] == 20
    assert row["paced_ms"]["over_20_pct"] == 0
    assert row["active_ms"]["over_17_pct"] == 50
    assert row["active_ms"]["p95"] == pytest.approx(18.9)
    lines = charts["cadence"].series
    assert next(line for line in lines if line.label == "rgb").linestyle != next(
        line for line in lines if line.label == "depth").linestyle
    assert all(line.linestyle == ":" for line in lines if "target" in line.label)


def test_mixed_timing_includes_last_paced_frame():
    from tools import mixed_lidar_d455_evidence as evidence

    assert hasattr(evidence, "frame_timing"), "Missing mixed frame timing"
    run = {"wall_s": 0.04, "samples": [[0, 10000000, []], [15000000, 12000000, []]]}
    timing = evidence.frame_timing(run)
    assert timing["paced_ms"]["p99_9"] == pytest.approx(24.99)
    assert timing["paced_ms"]["over_20_pct"] == 50
    assert timing["active_ms"]["max"] == 12

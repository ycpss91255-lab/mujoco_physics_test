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


def test_staged_depth_and_rgb_images(monkeypatch):
    path = bench.profile_path()
    if not path.is_file():
        pytest.skip("needs local models: staged D455 camera_bench.py")
    pytest.importorskip("mujoco")
    profile = bench.load_profile(path)
    assert [(s.width, s.height, s.hfov, s.vfov, s.near, s.far) for s in profile] == [
        (1280, 720, 87, 58, .6, 6), (1280, 800, 90, 65, .1, 20),
    ]
    hashed_sizes = []
    hash_payload = bench.sha256

    def track_hash_size(payload):
        hashed_sizes.append(memoryview(payload).nbytes)
        return hash_payload(payload)

    monkeypatch.setattr(bench, "sha256", track_hash_size)
    centers = []
    shapes = []

    def capture(frame, outputs):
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
    assert len(hashed_sizes) == 8
    assert max(hashed_sizes) <= 512


@pytest.fixture
def report(tmp_path, monkeypatch):
    import json
    from tools import d455_render_evidence as evidence

    charts = {}
    monkeypatch.setattr(evidence, "render", lambda plot, *_: charts.update({plot.name: plot}))
    for mode in bench.MODES:
        for pairs in bench.ARMS:
            streams = [{"kind": kind, "pair": pair, "capture_hz": 30, "distinct_hz": 30,
                        "mean_render_ms": 2} for pair in range(pairs) for kind in mode.split("-")]
            run = dict(run_env={"host": "test"}, mode=mode, pairs=pairs, streams=streams, app_wall_hz=60,
                       mean_render_ms_per_app_frame=5 * len(streams), peak_rss_mib=100, process_cpu_cores=1)
            for repeat in range(3):
                start = 2000 + 100 * repeat
                delta = 2 + 10 * pairs + (0, 100, -1)[repeat]
                run["gpu_memory_before"] = {"status": "device-wide", "mib": start}
                run["gpu_memory_end"] = {"status": "device-wide", "mib": start + delta}
                (tmp_path / f"run-{mode}-{pairs}-{repeat}.json").write_text(json.dumps(run))
    (tmp_path / "environment.json").write_text(json.dumps({"repeats": 3}))
    evidence.summarize(tmp_path, tmp_path / "result.json", tmp_path)
    return charts, json.loads((tmp_path / "result.json").read_text())


def test_paired_device_deltas_and_slope(report):
    _, result = report
    assert [row.get("gpu_delta_mib") for row in result["medians"]] == [2, 12, 22, 42] * 2
    for mode in bench.MODES:
        assert result["device_memory"][mode] == {"first_pair_mib": 10, "slope_mib_per_pair": 10}


def test_render_capacity_caps_app_rate(report):
    _, result = report
    assert [row.get("predicted_app_hz") for row in result["medians"]] == [60, 60, 60, 50, 60, 60, 50, 25]


def test_coincident_cadence_series_have_distinct_markers(report):
    charts, _ = report
    for name in ("app", "cadence"):
        lines = charts[name].series
        assert len({line.marker for line in lines}) == len(lines)
        assert lines[-1].linestyle == "--"


def test_gpu_memory_reports_device_scope_when_compute_pid_is_absent(monkeypatch):
    def query(args, **kwargs):
        output = "1024\n" if "--query-gpu=memory.used" in args else ""
        return bench.subprocess.CompletedProcess(args, 0, stdout=output)

    monkeypatch.setattr(bench.shutil, "which", lambda _: "nvidia-smi")
    monkeypatch.setattr(bench.subprocess, "run", query)
    assert bench.gpu_memory() == {"status": "device-wide", "mib": 1024}


def test_device_memory_is_sampled_even_with_compute_pid(monkeypatch):
    def query(args, **kwargs):
        output = "1024\n" if "--query-gpu=memory.used" in args else f"{bench.os.getpid()}, 40\n"
        return bench.subprocess.CompletedProcess(args, 0, stdout=output)

    monkeypatch.setattr(bench.shutil, "which", lambda _: "nvidia-smi")
    monkeypatch.setattr(bench.subprocess, "run", query)
    assert bench.gpu_memory() == {"status": "device-wide", "mib": 1024, "process_mib": 40}


def test_trial_gates_both_idle_endpoints():
    from tools import d455_render_evidence as evidence

    gate = evidence.reject
    idle = {"load": 12, "util_pct": 6, "mib": 2000}
    assert gate(idle, dict(idle, mib=1989)) == ["drift"]
    assert gate(dict(idle, load=25), dict(idle, util_pct=26)) == ["load", "utilization"]
    assert gate(dict(idle, util_pct=26), dict(idle, load=25)) == ["load", "utilization"]
    assert gate(idle, dict(idle, load=24, mib=2010, util_pct=25)) == []


def test_trial_ranges_and_environment(report):
    _, result = report
    assert result.get("run_env", {}).get("host") == "test"
    assert all("run_env" not in run for run in result["runs"])
    assert result["medians"][1]["ranges"]["gpu_delta_mib"] == [11, 12, 112]
    assert result["medians"][1]["streams"][0]["ranges"]["distinct_hz"] == [30, 30, 30]


def test_matrix_exhausts_retries_without_publishing_bad_trials(tmp_path, monkeypatch):
    import json
    from tools import d455_render_evidence as evidence

    samples = iter([{"load": 10, "util_pct": 2, "mib": m}
                    for m in [100, 100] * evidence.MAX_ATTEMPTS])
    monkeypatch.setattr(evidence, "idle_sample", lambda: next(samples))
    monkeypatch.setattr(evidence.time, "sleep", lambda _: None)
    paths = []

    def trial(command, check):
        path = evidence.Path(command[5])
        paths.append(path)
        path.write_text(json.dumps({"gpu_memory_before": {"mib": 120}, "gpu_memory_end": {"mib": 120}}))

    monkeypatch.setattr(evidence.subprocess, "run", trial)
    directory = tmp_path / "matrix"
    with pytest.raises(RuntimeError, match="budget exhausted"):
        evidence.matrix(directory, "test")
    assert len(paths) == evidence.MAX_ATTEMPTS
    assert not list(directory.glob("run-*.json"))
    assert (directory / "environment.json").is_file()

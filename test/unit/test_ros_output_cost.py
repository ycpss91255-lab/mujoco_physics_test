from src.script import exp_ros_output_cost as experiment


def test_pairs_keep_signed_deltas_and_weight_the_short_block():
    durations = iter([20, 30, 14, 20])
    result = experiment.measure_pairs(5, 2, lambda outputs, count: next(durations), ("imu",))
    assert result["block_steps"] == [3, 2]
    assert result["delta_ms"] == 0.8


def test_camera_framebuffer_expands_converted_model_height():
    from types import SimpleNamespace

    options = SimpleNamespace(timestep=0.002)
    framebuffer = SimpleNamespace(offwidth=768, offheight=432)
    quality = SimpleNamespace(offsamples=4)
    model = SimpleNamespace(
        opt=options, vis=SimpleNamespace(global_=framebuffer, quality=quality),
        light_castshadow=[True], nlight=1,
    )
    experiment.configure_model(model, 60)
    assert (framebuffer.offwidth, framebuffer.offheight) == (768, 480)
    assert options.timestep == 1 / 60
    assert quality.offsamples == 0
    assert model.light_castshadow == [False]


def test_camera_fills_the_ros_byte_array_in_place():
    from array import array
    from types import SimpleNamespace

    class Image:
        def __init__(self, **fields):
            self.header = SimpleNamespace()
            self._data = array("B")

        @property
        def data(self):
            return self._data

        @data.setter
        def data(self, payload):
            assert isinstance(payload, array)
            self._data = payload

    bridge = experiment.Bridge.__new__(experiment.Bridge)
    frames = []
    bridge.data = bridge.view = None
    bridge.types = {"camera": Image}
    bridge.publishers = {"camera": SimpleNamespace(publish=frames.append)}
    bridge.renderer = SimpleNamespace(
        update_scene=lambda *args, **kwargs: None,
        render=lambda: SimpleNamespace(tobytes=lambda: b"\x01\x02\x03"),
    )
    bridge.camera(None)
    assert frames[0].data.tolist() == [1, 2, 3]


def test_matched_sensor_cases_and_image_layout():
    assert {"depth", "rgb1280", "lidar_2d", "lidar_3d"} <= set(experiment.SENSORS)
    assert experiment.IMAGES["depth"] == (640, 480, "32FC1", 2560)
    assert experiment.IMAGES["rgb1280"] == (1280, 720, "rgb8", 3840)


def test_lidar_scan_geometry():
    import pytest

    np = pytest.importorskip("numpy")

    for layers, columns in [(1, 360), (16, 1800)]:
        rays = experiment.ray_grid(layers, columns)
        assert rays.shape == (layers, columns, 3)
        assert np.allclose(np.linalg.norm(rays, axis=2), 1)
        assert np.allclose(rays[:, 0, 2], np.sin(np.radians([0] if layers == 1 else range(-15, 16, 2))))


def test_matched_plot_keeps_lidar_unpaired_and_noise_separate(tmp_path):
    import json
    from tools import plot_results

    for key, case in [("depth30", "depth"), ("lidar3d", "lidar_3d")]:
        cases = {case: [{"delta_ms": 1}, {"delta_ms": 3}], "noise": [{"delta_ms": -0.1}]}
        (tmp_path / f"155-matched-{key}.json").write_text(json.dumps({"cases": cases}))
    plot = plot_results.matched_output_chart(tmp_path)
    actual, archive, noise = plot.series[:3]
    assert actual.y == (2, 2)
    assert getattr(plot, "linthresh", None) == 0.1
    assert getattr(actual, "bounds", None) == ((1, 1), (3, 3))
    assert archive.y == (0.8801,)
    assert archive.x == actual.x[:1]
    assert noise.y == (0.1, 0.1)


def test_depth_capture_uses_float_image_bytes():
    from array import array
    from types import SimpleNamespace

    frames = []
    bridge = experiment.Bridge.__new__(experiment.Bridge)
    bridge.data = bridge.view = None
    bridge.types = {"depth": lambda **fields: SimpleNamespace(header=SimpleNamespace(), data=array("B"), **fields)}
    bridge.publishers = {"depth": SimpleNamespace(publish=frames.append)}
    bridge.renderer = SimpleNamespace(
        update_scene=lambda *args, **kwargs: None,
        render=lambda: array("f", [1.25]),
    )
    bridge.camera(None, "depth")
    assert frames[0].encoding == "32FC1"
    assert frames[0].step == 2560
    assert frames[0].data.tobytes() == array("f", [1.25]).tobytes()
    assert experiment.CAPTURE_TOPICS == ("camera", "depth")


def test_prototype_reference_excludes_rgb60_and_lidar(tmp_path):
    import json
    from tools import plot_results

    for key in ("jsimu200", "depth30", "rgb30", "rgb60", "rgb1280", "lidar2d", "lidar3d"):
        cases = {"output": [{"delta_ms": 1}], "noise": [{"delta_ms": 0.01}]}
        (tmp_path / f"155-matched-{key}.json").write_text(json.dumps({"cases": cases}))
    plot = plot_results.matched_output_chart(tmp_path)
    assert "Isaac prototype (#365)" in [line.label for line in plot.series]
    reference = plot.series[-1]
    assert reference.x == tuple(plot.series[0].x[i] for i in (0, 1, 2, 4))
    assert reference.y == (0.040, 0.804, 0.448, 0.630)


def test_output_environment_is_separate(monkeypatch):
    monkeypatch.setenv("ROS_DISTRO", "jazzy")
    monkeypatch.setenv("ROS_DOMAIN_ID", "155")
    assert hasattr(experiment, "output_environment")
    env = experiment.output_environment("3.4.0", "llvmpipe (LLVM 20.1.2, 256 bits)", 1.2, 2.3)
    assert env["mujoco"] == "3.4.0"
    assert env["renderer"] == "llvmpipe (LLVM 20.1.2, 256 bits)"
    assert env["ros_distro"] == "jazzy"
    assert env["ros_domain_id"] == 155
    assert (env["load_1min_before"], env["load_1min_after"]) == (1.2, 2.3)
    assert env["image"].endswith("ceb0eb1d04a5e0c07c2b9e7a963ba88fb2b5086d1eceaf5e9d03339d98f7266c")
    assert env["dockerfile"] == "tools/jetbot.Dockerfile"


def test_lidar_omits_normal_buffer_on_rc2(monkeypatch):
    from array import array
    import sys
    from types import SimpleNamespace
    import pytest

    np = pytest.importorskip("numpy")
    calls = []

    def cast(*args):
        calls.append(args[9:])
        args[8][:] = 1.0

    monkeypatch.setitem(sys.modules, "mujoco", SimpleNamespace(mj_multiRay=cast))
    monkeypatch.setitem(sys.modules, "sensor_msgs.msg", SimpleNamespace(PointField=None))
    bridge = experiment.Bridge.__new__(experiment.Bridge)
    bridge.model = bridge.data = None
    bridge.robot = SimpleNamespace(xpos=np.zeros(3), xmat=np.eye(3), id=1)
    bridge.mount = np.eye(3)
    bridge.rays = {"lidar_2d": np.ones((1, 360, 3))}
    bridge.types = {"lidar_2d": lambda: SimpleNamespace(header=SimpleNamespace(), ranges=array("f"))}
    bridge.publishers = {"lidar_2d": SimpleNamespace(publish=lambda msg: None)}
    bridge.lidar(None, "lidar_2d")
    assert calls == [(None, 360, 30.0)]


def test_capture_disables_warmup(monkeypatch, tmp_path):
    import hashlib
    import sys

    model = tmp_path / experiment.MODEL
    model.parent.mkdir()
    model.write_bytes(b"fixture")
    monkeypatch.setenv("ISAAC_TEST_MODELS", str(tmp_path))
    monkeypatch.setattr(experiment, "MODEL_SHA256", hashlib.sha256(b"fixture").hexdigest(), raising=False)
    warmups = []
    monkeypatch.setattr(experiment, "run", lambda args, *_: warmups.append(args.warmup_sec))
    for extra in ([], ["--capture", "camera.raw"], ["--capture", "depth.raw", "--case", "depth"]):
        monkeypatch.setattr(sys, "argv", ["runner", "--out", str(tmp_path / "out.json"), *extra])
        experiment.main()
    assert warmups == [30, 0, 0]


def test_rejects_different_jetbot_before_ros(monkeypatch, tmp_path):
    import sys

    model = tmp_path / experiment.MODEL
    model.parent.mkdir()
    model.write_bytes(b"wrong conversion")
    monkeypatch.setenv("ISAAC_TEST_MODELS", str(tmp_path))
    monkeypatch.setattr(sys, "argv", ["runner", "--out", str(tmp_path / "out.json")])
    calls = []
    monkeypatch.setattr(experiment, "run", lambda *_: calls.append(True))
    try:
        experiment.main()
    except SystemExit as error:
        assert error.code == 2
    assert calls == []


def test_integer_callback_ticks(monkeypatch, tmp_path):
    import json
    from tools import plot_results

    names = ("noise", "joints", "count_2", "count_3", "count_4")
    data = {"item": "155", "cases": {name: [{"delta_ms": i}] for i, name in enumerate(names)}}
    path = tmp_path / "155.json"
    path.write_text(json.dumps(data))
    ticks = []
    monkeypatch.setattr(plot_results, "render", lambda *args, xticks=None: ticks.append(xticks))
    plot_results.main([str(path), "--out-dir", str(tmp_path)])
    assert ticks == [(0, 1, 2, 3, 4)]


def test_load_gate_includes_eight(monkeypatch):
    import pytest

    monkeypatch.setattr(experiment, "load_1min", lambda: 8.0)
    assert hasattr(experiment, "starting_load")
    assert experiment.starting_load() == 8.0
    monkeypatch.setattr(experiment, "load_1min", lambda: 8.01)
    with pytest.raises(SystemExit) as stopped:
        experiment.starting_load()
    assert stopped.value.code == 75


def test_results_exclude_kernel_and_ipv4_like_values(monkeypatch):
    import json
    import re
    from pathlib import Path

    monkeypatch.setenv("ROS_DISTRO", "jazzy")
    results = Path(__file__).parents[1] / "results"
    records = [json.loads(path.read_text()) for path in results.glob("155*.json")]
    records.append({"run_env": experiment.output_environment("3.12.0", "test", 1, 2)})
    for record in records:
        assert not re.search(r"(?<!\d)(?:\d{1,3}\.){3}\d{1,3}(?!\d)", json.dumps(record))
        assert "kernel" not in record["run_env"]


def test_camera_levels_flag_repeat_and_block_spread():
    def repeat(a, b):
        times = iter([2, 2 + a * 2, 1 + b, 1])
        return experiment.measure_pairs(3, 2, lambda *_: next(times), ("camera",))

    runs = [repeat(x, x) for x in (3.84, 7.07, 7.42)]
    assert hasattr(experiment, "timing_levels")
    summary = experiment.timing_levels(runs)
    assert summary["spread"] and summary["mixed_levels"]
    assert summary["median_ms"] == 7.07
    assert [run["level"] for run in runs] == ["low", "high", "high"]
    runs = [repeat(4, 8), repeat(4, 8)]
    summary = experiment.timing_levels(runs)
    assert summary["mixed_levels"] and not summary["spread"]
    assert runs[0]["block_delta_ms"] == [4, 8]
    assert runs[0]["block_levels"] == ["low", "high"]
    assert runs[0]["level"] == "mixed"
    assert not experiment.timing_levels([repeat(7, 9)])["mixed_levels"]


def test_session_medians_detect_between_launch_variation():
    def session(*values):
        return [{"delta_ms": x, "block_steps": [1], "enabled_block_ms": [x],
                 "baseline_block_ms": [0]} for x in values]

    assert hasattr(experiment, "session_summary")
    sessions = [session(x, x, x) for x in (4, 5, 4, 5)]
    assert not experiment.session_summary(sessions)["disagreement"]
    sessions[-1] = session(7, 8, 8)
    result = experiment.session_summary(sessions)
    assert result["medians_ms"] == [4, 5, 4, 8]
    assert result["envelope_ms"] == [4, 8]
    assert result["disagreement"]
    assert not any(level["mixed_levels"] for level in result["sessions"])


def test_camera_charts_bound_session_medians(tmp_path):
    import json
    from tools import plot_results

    runs = [{"delta_ms": x} for x in (1, 3, 3, 6, 6, 12)]
    names = ("noise", "joints", "odom_tf", "imu", "camera", "count_2", "count_3", "count_4")
    summary = {"medians_ms": [3, 6]}
    data = {"cases": dict.fromkeys(names, runs), "session_summary": dict.fromkeys(("camera", "count_4"), summary)}
    for panel in plot_results.ros_output_cost_charts(data):
        assert getattr(panel, "linthresh", None) == 0.1
        assert [series.y[-1] for series in panel.series] == [4.5, 3, 6]
    data["cases"] = {"noise": runs, "camera": runs}
    (tmp_path / "155-matched-rgb1280.json").write_text(json.dumps(data))
    actual, archive = plot_results.matched_output_chart(tmp_path).series[:2]
    assert actual.bounds == ((3,), (6,))
    assert archive.bounds == ((4.5492,), (5.8024,))


def test_combine_preserves_session_boundaries_and_noise():
    import pytest

    def sample(delta, hz=60):
        run = {"delta_ms": delta, "block_steps": [1], "enabled_block_ms": [delta],
               "baseline_block_ms": [0]}
        return {"step_hz": hz, "cases": {"camera": [run]},
                "run_env": {"load_1min_before": delta, "load_1min_after": delta + 1,
                            "repeat_load_1min": {"camera": [delta + 1]}}}

    retained = sample(1)
    retained["run_env"]["started_utc"] = "baseline"
    retained["run_env"]["launch"] = {"nproc_before": 12, "nproc_after": 12}
    retained["run_env"]["repeat_nproc"] = {"noise": [12]}
    retained["pending"] = {"camera": "pending low-load re-measurement"}
    retained["run_env"]["camera_gate_checks"] = [{"load_1min": 20}]
    retained["cases"] = {"noise": [{"delta_ms": 0}]}
    retained["run_env"]["repeat_load_1min"] = {"noise": [2]}
    assert hasattr(experiment, "combine_sessions")
    result = experiment.combine_sessions(retained, [sample(3), sample(6)])
    assert "pending" not in result
    assert result["run_env"]["retained_run"]["started_utc"] == "baseline"
    assert result["run_env"]["retained_run"]["launch"]["nproc_before"] == 12
    assert result["run_env"]["retained_run"]["repeat_nproc"] == {"noise": [12]}
    assert result["cases"]["noise"] == [{"delta_ms": 0}]
    assert [run["session"] for run in result["cases"]["camera"]] == [1, 2]
    assert result["session_summary"]["camera"]["envelope_ms"] == [3, 6]
    assert [env["load_1min_before"] for env in result["run_env"]["sessions"]] == [3, 6]
    with pytest.raises(ValueError):
        experiment.combine_sessions(retained, [sample(3), sample(6, 30)])


def test_pending_camera_keeps_isaac_and_leaves_a_gap(tmp_path):
    import json
    from math import isnan
    from tools import plot_results

    runs = [{"delta_ms": 1}]
    cases = dict.fromkeys(("noise", "joints", "odom_tf", "imu", "count_2", "count_3"), runs)
    data = {"cases": cases, "pending": {"camera": "pending", "count_4": "pending"}}
    panels = list(plot_results.ros_output_cost_charts(data))
    assert len(panels) == 2
    for panel in panels:
        assert all(isnan(line.y[-1]) for line in panel.series)
    data["cases"] = {"noise": runs}
    data["pending"] = {"camera": "pending"}
    (tmp_path / "155-matched-rgb30.json").write_text(json.dumps(data))
    actual, archive = plot_results.matched_output_chart(tmp_path).series[:2]
    assert isnan(actual.y[0])
    assert archive.y == (1.1987,)


def test_timed_capture_excludes_warmup_and_next_block():
    assert hasattr(experiment, "capture_frame")
    assert not experiment.capture_frame(99, 100, 0, 120)
    assert experiment.capture_frame(100, 100, 0, 120)
    assert experiment.capture_frame(200, 100, 119, 120)
    assert not experiment.capture_frame(201, 100, 120, 120)


def test_slow_warmup_stops_at_wall_deadline(monkeypatch):
    ticks = iter([0, 0.6, 1.2])
    monkeypatch.setattr(experiment, "monotonic", lambda: next(ticks))
    assert hasattr(experiment, "warmup_steps")
    assert list(experiment.warmup_steps(1)) == [0, 1]


def test_software_renderer_metadata(monkeypatch):
    monkeypatch.setenv("ROS_DISTRO", "jazzy")
    renderer = "llvmpipe (LLVM 17.0.6, 256 bits)"
    env = experiment.output_environment("3.12.0", renderer, 1, 2)
    assert "gpu" not in env
    assert env["renderer"] == renderer
    assert env["dockerfile"] == "tools/jetbot.Dockerfile"


def test_noise_can_match_large_framebuffer():
    assert hasattr(experiment, "image_mode")
    assert experiment.image_mode(["noise"], "rgb1280") == "rgb1280"
    assert experiment.image_mode(["depth"], "camera") == "depth"

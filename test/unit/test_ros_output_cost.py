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
    env = experiment.output_environment("3.4.0", "D3D12 (NVIDIA GeForce RTX 5070 Ti)", 1.2, 2.3)
    assert env["mujoco"] == "3.4.0"
    assert env["gpu"] == "NVIDIA GeForce RTX 5070 Ti"
    assert env["renderer"] == "D3D12 (NVIDIA GeForce RTX 5070 Ti)"
    assert env["ros_distro"] == "jazzy"
    assert env["ros_domain_id"] == 155
    assert (env["load_1min_before"], env["load_1min_after"]) == (1.2, 2.3)
    assert env["image"].endswith("ceb0eb1d04a5e0c07c2b9e7a963ba88fb2b5086d1eceaf5e9d03339d98f7266c")
    assert env["dockerfile"] == "docker/155.Dockerfile"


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

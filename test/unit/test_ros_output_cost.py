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

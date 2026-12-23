import pytest

from src.script import exp_jetbot_armature as exp


def test_spectrum_preserves_antiphase_wheel_ripple():
    np = pytest.importorskip("numpy")
    time = np.arange(exp.HZ * exp.WINDOW_S) / exp.HZ
    wave = np.sin(2 * np.pi * 8 * time)
    trace = np.column_stack((10 + 3 * wave, 10 - 2 * wave))

    metrics, frequencies, amplitudes = exp.measure(trace)

    assert metrics["dominant_hz"] == [8.0, 8.0]
    assert metrics["std_rad_s"] == pytest.approx([3 / np.sqrt(2), 2 / np.sqrt(2)])
    assert metrics["peak_to_peak_rad_s"] == pytest.approx(np.ptp(trace, axis=0))
    assert amplitudes[frequencies == 8][0] == pytest.approx([3, 2], rel=0.001)


def test_jetbot_zero_armature_airborne_control():
    if not exp.model_path().is_file():
        pytest.skip("needs local models: converted/jetbot-4.2.xml")
    mujoco = pytest.importorskip("mujoco")
    grounded = exp.run_case(mujoco, "Newton", "implicitfast", 0.0)
    airborne = exp.run_case(mujoco, "Newton", "implicitfast", 0.0, airborne=True)

    assert grounded[0].shape == airborne[0].shape == (exp.HZ * exp.DURATION_S, 2)
    assert grounded[1]["contact_ticks"] > 0
    assert airborne[1]["contact_ticks"] == 0
    assert exp.measure(airborne[0])[0]["mean_rad_s"] == pytest.approx([10, 10], abs=0.01)


def test_jetbot_recording_shows_ground_throughout(monkeypatch, tmp_path):
    if not exp.model_path().is_file():
        pytest.skip("needs local models: converted/jetbot-4.2.xml")
    mujoco = pytest.importorskip("mujoco")
    np = pytest.importorskip("numpy")
    from contextlib import contextmanager

    from tools import record_law_videos

    ground_visible = []

    @contextmanager
    def encoder(path, size):
        yield lambda frame: None

    def inspect_frame(image, *labels):
        pixels = np.asarray(image)
        foreground = pixels[3 * len(pixels) // 4:]
        ground_visible.append(np.mean(np.any(foreground > 16, axis=2)) > 0.9)
        return image

    monkeypatch.setattr(record_law_videos, "encoder", encoder)
    monkeypatch.setattr(record_law_videos, "hud", inspect_frame)
    trace, _ = exp.run_case(mujoco, "Newton", "implicitfast", 0)
    exp.record(mujoco, tmp_path / "jetbot.mp4", trace)

    assert sum(ground_visible) == exp.WINDOW_S * exp.HZ


def test_zero_armature_solver_controls():
    if not exp.model_path().is_file():
        pytest.skip("needs local models: converted/jetbot-4.2.xml")
    mujoco = pytest.importorskip("mujoco")
    controls = exp.solver_controls(mujoco)
    assert set(controls) == {"elliptic", "iterations_200"}
    for key, cone, iterations in (("elliptic", "elliptic", 100),
                                  ("iterations_200", "pyramidal", 200)):
        case = controls[key]
        assert case["cone"] == cone
        assert case["solver_iterations"] == iterations
        assert case["contact_ticks"] > 0
        assert min(case["metrics"]["std_rad_s"]) > 0

import math

import pytest

from src.script.exp_jetbot_240hz import HZ, model_path, summarize, trial


def test_spectrum_recovers_twenty_second_period_and_signed_error():
    np = pytest.importorskip("numpy")
    time = np.arange(80 * HZ) / HZ
    speed = 8.84 + 2 * np.sin(2 * np.pi * time / 20)
    result = summarize(np.column_stack((speed, speed)))
    assert result["low_frequency_peak"]["period_s"] == pytest.approx(20, abs=0.2)
    assert result["low_frequency_peak"]["amplitude_rad_s"] == pytest.approx(2, abs=0.05)
    assert result["late_mean_error_rad_s"] == pytest.approx([-1.16, -1.16])
    constant = summarize(np.full((80 * HZ, 2), 10.0))
    assert constant["low_frequency_peak"] is None


def test_converted_jetbot_completes_a_240hz_step():
    path = model_path()
    if not path.is_file():
        pytest.skip("needs local models: converted Jetbot MJCF under ISAAC_TEST_MODELS")
    mujoco = pytest.importorskip("mujoco")
    model = mujoco.MjModel.from_xml_path(str(path))
    trace = trial(model, "Newton", "implicitfast", 0.1, duration=5)
    assert len(trace) == 1200
    assert math.isclose(model.opt.timestep, 1 / 240)
    assert all(trace[-1] > trace[0] + 1)

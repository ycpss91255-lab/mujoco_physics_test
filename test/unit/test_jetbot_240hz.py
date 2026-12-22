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


@pytest.mark.parametrize("substeps", [1, 10])
def test_converted_jetbot_completes_a_240hz_step(substeps):
    path = model_path()
    if not path.is_file():
        pytest.skip("needs local models: converted Jetbot MJCF under ISAAC_TEST_MODELS")
    mujoco = pytest.importorskip("mujoco")
    model = mujoco.MjModel.from_xml_path(str(path))
    trace = trial(model, "Newton", "implicitfast", 0.1, duration=5, substeps=substeps)
    assert len(trace) == 1200
    assert math.isclose(model.opt.timestep, 1 / (240 * substeps))
    assert all(trace[-1] > trace[0] + 1)


def test_isaac_window_and_off_bin_peak_spacing():
    np = pytest.importorskip("numpy")
    time = np.arange(1, 80 * HZ + 1) / HZ
    speed = 10 + 3 * np.cos(2 * np.pi * (time - 9) / 14.1)
    trace = np.column_stack((speed, speed + 0.1))
    trace[6 * HZ] = 11.5
    result = summarize(trace)
    window = trace[2400:3600]
    stats = result.get("window_10_15s", {})
    assert stats.get("mean_error_rad_s") == pytest.approx(window.mean(axis=0) - 10)
    assert stats["std_rad_s"] == pytest.approx(window.std(axis=0))
    assert stats["min_rad_s"] == pytest.approx(window.min(axis=0))
    assert stats["max_rad_s"] == pytest.approx(window.max(axis=0))
    assert result["first_peak_s"] == pytest.approx([9, 9])
    assert result["first_peak_rad_s"] == pytest.approx([13, 13.1])
    assert result["mean_peak_spacing_s"] == pytest.approx(14.1, abs=1 / HZ)
    assert result["low_frequency_peak"]["period_s"] == pytest.approx(80 / 6)
    assert summarize(np.full_like(trace, 10))["mean_peak_spacing_s"] is None


def test_retuned_pi_converges_with_measured_wheel_inertia():
    from src.script import exp_jetbot_240hz as experiment

    assert ("Newton", "implicitfast", 0.1, 10, 0.5, 2.0) in getattr(experiment, "CASES", ())
    path = model_path()
    if not path.is_file():
        pytest.skip("needs local models: converted Jetbot MJCF under ISAAC_TEST_MODELS")
    mujoco = pytest.importorskip("mujoco")
    model = mujoco.MjModel.from_xml_path(str(path))
    for armature in (0.0, 0.001, 0.1):
        _, row = experiment.run_case(model, "Newton", "implicitfast", armature, 10,
                                     0.5, 2.0, duration=15)
        assert row["wheel_dof_M0_kg_m2"] == pytest.approx([armature + 0.00014031] * 2, abs=1e-8)
    assert (row["kp"], row["ki"]) == (0.5, 2.0)
    assert max(map(abs, row["window_10_15s"]["mean_error_rad_s"])) < 0.001
    assert max(row["window_10_15s"]["std_rad_s"]) < 0.005

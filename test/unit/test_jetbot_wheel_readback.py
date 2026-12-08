import pytest

from src.script.exp_jetbot_wheel_readback import model_path, step_rates, trial


def test_sensor_at_step_return_keeps_its_own_sample():
    rates = step_rates([0, 0], [1, 2], [8, 9], [10, 20], [8, 9], [10, 20], 0.1)
    assert rates["finite_difference"] == [10, 20]
    assert rates["sensor_at_return"] == [8, 9]
    assert rates["sensor_end"] == [10, 20]


@pytest.mark.parametrize("integrator", ("Euler", "implicitfast", "RK4"))
def test_jetbot_wheel_readback(integrator):
    path = model_path()
    if not path.is_file():
        pytest.skip("needs local models: staged NVIDIA Jetbot conversion")
    run = trial(path, integrator, 60, 10, duration=2)
    assert run["contacts"]["max"] > 0
    assert min(run["steady_mean_rad_s"]["finite_difference"]) > 8
    assert max(run["max_abs_rad_s"]["sensor_end_minus_qvel_end"]) < 1e-12
    if integrator != "RK4":
        assert max(run["max_abs_rad_s"]["qvel_end"]) < 1e-11
        assert max(run["max_abs_rad_s"]["sensor_return_minus_qvel_start"]) < 1e-12
        assert max(run["max_abs_rad_s"]["sensor_at_return"]) > 0.01
    else:
        assert max(run["max_abs_rad_s"]["qvel_end"]) > 0.01

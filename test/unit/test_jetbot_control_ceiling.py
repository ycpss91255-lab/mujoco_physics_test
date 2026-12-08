import os

import pytest

from src.script import exp_jetbot_control_ceiling as experiment


def test_pi_saturation_allows_immediate_reversal():
    controller = experiment.WheelController(torque_limit=0.1)
    for _ in range(1000):
        assert controller.update(100.0, 0.001) == 0.1
    assert controller.update(-100.0, 0.001) == -0.1
    assert controller.integral == 0.0


@pytest.mark.parametrize("solver", ("Newton", "PGS", "CG"))
def test_jetbot_control_and_sensor_cadence(solver):
    path = experiment.model_path()
    if os.environ.get("GITHUB_ACTIONS") == "true" or not path.is_file():
        pytest.skip("needs local models: converted Jetbot MJCF under ISAAC_TEST_MODELS")
    import mujoco

    model = mujoco.MjModel.from_xml_path(str(path))
    row = experiment.trial(model, 1000, 10, 1.0, solver=solver)
    assert row["solver"] == solver
    assert model.opt.solver == getattr(mujoco.mjtSolver, f"mjSOL_{solver.upper()}")
    assert row["physics_steps"] == 10000
    assert row["sensor_samples"] == 1000
    assert row["sensor_sim_hz"] == pytest.approx(1000)
    assert row["reaction_physics_steps"] is not None
    assert row["forward_displacement_m"] > 0.03

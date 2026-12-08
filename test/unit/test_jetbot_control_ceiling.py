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


def test_tick_cost_law_predicts_held_out_frequencies():
    rows = [
        dict(solver=solver, control_hz=hz, substeps=steps,
             rtf=1 / (hz * (tick_s + steps * step_s)))
        for solver, tick_s, step_s in (("Newton", 4e-6, 8e-6), ("CG", 6e-6, 7e-6))
        for hz in (480, 10000, 50000, 100000)
        for steps in (1, 10)
    ]
    rows[-1]["rtf"] *= 2
    assert hasattr(experiment, "tick_cost_laws")
    newton, cg = experiment.tick_cost_laws(rows)
    assert newton["tick_cost_s"] == pytest.approx(4e-6)
    assert newton["step_cost_s"] == pytest.approx(8e-6)
    one, ten = newton["lanes"]
    assert one["predicted_ceiling_hz"] == pytest.approx(1 / 12e-6)
    assert one["measured_ceiling_bracket_hz"] == [50000, 100000]
    assert ten["predicted_ceiling_hz"] == pytest.approx(1 / 84e-6)
    assert newton["pass"]
    assert not cg["pass"]
    check = cg["lanes"][-1]["checks"][-1]
    assert not check["used_for_fit"]
    assert check["relative_error"] == pytest.approx(0.5)

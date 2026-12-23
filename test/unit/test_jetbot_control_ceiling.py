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


def test_sweep_environment(monkeypatch, tmp_path):
    import json
    import sys
    from types import SimpleNamespace

    out = tmp_path / "sweep.json"
    monkeypatch.setattr(sys, "argv", ["sweep", "--out", str(out), "--host", "WSL2"])
    monkeypatch.setattr(experiment, "model_path", lambda: tmp_path / "model.xml")
    experiment.model_path().touch()
    model = SimpleNamespace(from_xml_path=lambda path: object())
    monkeypatch.setitem(sys.modules, "mujoco", SimpleNamespace(MjModel=model, __version__="4.1"))
    monkeypatch.setattr(experiment, "FREQUENCIES", ())
    loads = iter([(i, 0, 0) for i in range(1, 7)])
    monkeypatch.setattr(os, "getloadavg", lambda: next(loads))
    monkeypatch.setenv("PHYSICS_IMAGE", "sim")
    monkeypatch.setenv("PHYSICS_GPU", "gpu")
    monkeypatch.setenv("PHYSICS_GIT_SHA", "abc")
    experiment.main()
    data = json.loads(out.read_text())
    assert "host" not in data["params"]
    env = data["run_env"]
    assert env["mujoco"] == data["engine_version"]["mujoco"] == "4.1"
    assert env["host"] == "WSL2" and env["image"] == "sim" and env["gpu"] == "gpu"
    assert "passes" in env
    assert [(p["load_1min_before"], p["load_1min_after"]) for p in env["passes"]] == [
        (1, 2), (3, 4), (5, 6)]


def test_repeat_blocks_shuffle_all_combinations(monkeypatch):
    calls = []

    def capture(model, hz, steps, duration, *, solver):
        calls.append((hz, steps, solver))
        return {}

    monkeypatch.setattr(experiment, "trial", capture)
    assert hasattr(experiment, "sweep")
    rows = experiment.sweep(None)
    expected = {(hz, n, s) for hz in experiment.FREQUENCIES
                for n in experiment.SUBSTEPS for s in experiment.SOLVERS}
    blocks = [calls[i:i + len(expected)] for i in range(0, len(calls), len(expected))]
    assert len(blocks) == experiment.REPEATS
    assert all(set(block) == expected for block in blocks)
    assert len({tuple(block) for block in blocks}) == len(blocks)
    assert [r["repeat"] for r in rows] == [i for i in range(1, 4) for _ in expected]
    experiment.sweep(None)
    assert calls[:len(rows)] == calls[len(rows):]


def test_minimum_timed_ticks():
    assert hasattr(experiment, "duration_s")
    for hz in experiment.FREQUENCIES:
        assert round(hz * experiment.duration_s(hz)) == (
            55000 if hz == 1000000 else max(8000, hz))


def test_rebound_and_middle_pass_failure():
    batches = [
        [dict(solver="PGS", control_hz=hz, substeps=n, rtf=value,
              sensor_samples=1, control_ticks=1, missing_stamps=0, duplicate_stamps=0,
              reaction_physics_steps=1)
         for hz, rtf in zip((10000, 60000, 70000, 80000, 100000), values)
         for n, value in ((1, rtf), (10, 12000 / hz))]
        for values in ((7.5, 1.25, 1.1, .94, .75), (7.5, 1.289, .4, 1.036, .742),
                       (6.5, 1.1, .93, .81, .65))
    ]
    lane = experiment.tick_cost_laws(batches[1])[0]["lanes"][0]
    assert lane["measured_ceiling_bracket_hz"] == [70000, 80000]
    summary, laws, checks = experiment.summarize(batches)
    assert summary["ceiling_ranges_hz"]["PGS"]["1"] == [60000, 80000]
    assert [law["pass"] for law in laws] == [True, False, True]
    assert not summary["tick_cost_all_passes"]
    assert all(check["pass"] for check in checks)
    batches[2][0]["missing_stamps"] = 1
    assert not all(check["pass"] for check in experiment.summarize(batches)[2])


def test_converted_jetbot_path(monkeypatch, tmp_path):
    monkeypatch.setenv("ISAAC_TEST_MODELS", str(tmp_path))
    assert experiment.model_path() == tmp_path / "converted" / "jetbot-4.2.xml"


def test_chart_series_have_distinct_colors(monkeypatch, tmp_path):
    plt = pytest.importorskip("matplotlib.pyplot")
    from matplotlib.colors import to_rgba

    labels = {}

    def capture(figure, path, **kwargs):
        for line in figure.axes[0].lines:
            if line.get_label().startswith(("Isaac", "MuJoCo")):
                labels[line.get_label()] = to_rgba(line.get_color())

    monkeypatch.setattr(plt.Figure, "savefig", capture)
    checks = [dict(measured_rtf=1, predicted_rtf=1)] * len(experiment.FREQUENCIES)
    lanes = [dict(substeps=n, checks=checks) for n in experiment.SUBSTEPS]
    laws = [dict(pass_number=1, solver=s, lanes=lanes) for s in experiment.SOLVERS]
    experiment.chart(laws, tmp_path / "chart.png")
    assert len(set(labels.values())) == len(labels) == 9

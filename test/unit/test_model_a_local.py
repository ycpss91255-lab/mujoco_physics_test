import json

import pytest


def test_staged_model_is_required_before_running(monkeypatch, tmp_path):
    pytest.importorskip("mujoco")
    from src.script.common import model_a

    monkeypatch.setenv("ISAAC_TEST_MODELS", str(tmp_path))
    with pytest.raises(FileNotFoundError, match="needs local models"):
        model_a.run_local()


def test_recorder_captures_the_local_model_trial():
    from tools.record_law_videos import CASES, case_times

    case, = CASES["94-local"]
    assert len(case_times(case)) == 42 * 60


@pytest.mark.parametrize("matched", [False, True])
def test_local_result_includes_warmup_and_plot_samples(monkeypatch, tmp_path, matched):
    pytest.importorskip("mujoco")
    from src.script.common import experiments, model_a
    from tools.isaac_adapter import load_reference
    from tools.plot_results import charts

    monkeypatch.setenv("ISAAC_TEST_MODELS", str(tmp_path))
    monkeypatch.setenv("PHYSICS_GIT_SHA", "test")
    monkeypatch.setenv("PHYSICS_RENDERER", "test renderer")
    fixture = tmp_path / "converted" / "mujoco" / "model-a.xml"
    fixture.parent.mkdir(parents=True)
    fixture.write_text(f"<mujoco><worldbody>{model_a.primitive_models()}</worldbody></mujoco>")
    output = tmp_path / "matched.json"

    experiments.save("94-local", output, matched=matched)

    result = json.loads(output.read_text())
    assert "run_env" in result
    assert result["run_env"]["mujoco"] == result["engine_version"]["mujoco"]
    assert result["run_env"]["renderer"] == "test renderer"
    assert "image" not in result
    expected_dt = load_reference("#94")["physics_dt"] if matched else 0.001
    assert result["params"]["dt_s"] == expected_dt
    assert result["params"]["fixture"] == "forklift_blocky.usda"
    measurements = result["measurements"]
    drop = next(body for body in measurements["bodies"] if body["name"] == "drop_a")
    assert drop["displacement_m"] > 0.8
    assert drop["max_speed_mps"] > 3
    assert measurements["frames"][0]["t_s"] < 2
    assert measurements["frames"][-1]["t_s"] == pytest.approx(42)
    assert {plot.name for plot in charts(result)} == {"chassis-error", "body-displacement"}


def test_only_clutter_translation_is_damped(monkeypatch):
    mujoco = pytest.importorskip("mujoco")
    from src.script.common import model_a

    def inspect(model):
        for name in ("chassis", "pallet", *(row[0] for row in model_a.CLUTTER)):
            body = model.body(name)
            start = int(body.dofadr[0])
            damping = 0 if name in ("chassis", "pallet") else 0.2 * body.mass[0]
            assert model.dof_damping[start:start+6] == pytest.approx([damping]*3 + [0]*3)
        raise StopIteration

    monkeypatch.setattr(mujoco, "MjData", inspect)
    with pytest.raises(StopIteration):
        model_a.run(fixture_bodies=model_a.primitive_models())


def test_staged_pallet_mass():
    import os
    from pathlib import Path

    root = Path(os.getenv("ISAAC_TEST_MODELS", "~/isaac_test_models")).expanduser()
    if not (root / "converted/mujoco/model-a.xml").is_file():
        pytest.skip("needs local models: converted/mujoco/model-a.xml")
    pytest.importorskip("mujoco")
    from src.script.common import model_a

    params, measurements = model_a.run_local(1/60)
    assert params["pallet_mass_kg"] == pytest.approx(25)
    assert measurements["stable"]
    assert all(row["settled"] for row in measurements["bodies"])

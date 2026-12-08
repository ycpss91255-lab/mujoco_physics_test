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
    fixture = tmp_path / "converted" / "mujoco" / "model-a.xml"
    fixture.parent.mkdir(parents=True)
    fixture.write_text(f"<mujoco><worldbody>{model_a.primitive_models()}</worldbody></mujoco>")
    output = tmp_path / "matched.json"

    experiments.save("94-local", output, matched=matched)

    result = json.loads(output.read_text())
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

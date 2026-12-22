import json
from pathlib import Path

import pytest

RESULT = Path(__file__).parents[1] / "results/pallet-insertion.json"


def test_real_model_is_external_and_required(monkeypatch, tmp_path):
    from src.script import exp_pallet_insertion

    monkeypatch.setenv("ISAAC_TEST_MODELS", str(tmp_path))
    with pytest.raises(FileNotFoundError, match="needs local models"):
        exp_pallet_insertion.fixture_directory()


def test_free_fork_reaches_the_analytic_penetration():
    pytest.importorskip("mujoco")
    from src.script import exp_pallet_insertion

    result, points = exp_pallet_insertion.measure_lane("free_control", None)
    assert len(points) == 320
    assert result["best_penetration_m"] == pytest.approx(0.5 * 319 / 60 - 0.03, abs=1e-9)
    assert result["any_entered"]


def test_recorded_decomposition_has_conversion_settings():
    result = json.loads(RESULT.read_text())
    assert "conversion" in result
    settings = result["conversion"]["parameters"]
    assert settings["resolution"] == 500000
    assert settings["maxConvexHulls"] == settings["maxNumVerticesPerCH"] == 64
    assert settings["minimumVolumePercentErrorAllowed"] == 0
    assert settings["shrinkWrap"]
    for lane in result["lanes"]:
        assert len(lane["samples"]) == 320
        assert [fork["lateral_y_m"] for fork in lane["forks"]] == [-0.15, 0, 0.15]
        for index, fork in enumerate(lane["forks"]):
            assert fork["penetration_m"] == max(sample["penetration_m"][index] for sample in lane["samples"])


def test_staged_pallet_outcomes():
    from src.script import exp_pallet_insertion as experiment

    try:
        directory = experiment.fixture_directory()
    except FileNotFoundError as error:
        pytest.skip(str(error))
    pytest.importorskip("mujoco")
    result = json.loads(RESULT.read_text())
    for lane in experiment.LANES[1:]:
        summary, _ = experiment.measure_lane(lane, directory)
        depths = [fork["penetration_m"] for fork in summary["forks"]]
        if lane == "convexDecomposition":
            recorded = next(row for row in result["lanes"] if row["lane"] == lane)
            assert result["conversion"]["parameters"]["resolution"] == 500000
            assert summary["pallet_collision_geoms"] == 64
            expected = [fork["penetration_m"] for fork in recorded["forks"]]
            assert depths == pytest.approx(expected, abs=1e-5)
        else:
            assert max(depths) < 0.30


def test_chart_can_be_generated_from_results(tmp_path):
    from src.script import exp_pallet_insertion as experiment

    pytest.importorskip("matplotlib")
    output = tmp_path / "chart.png"
    experiment.write_chart(RESULT, output)
    assert output.read_bytes().startswith(b"\x89PNG")

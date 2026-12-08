import pytest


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

import pytest


def test_requires_external_converted_fixture(monkeypatch, tmp_path):
    from src.script import exp_proto_sag

    monkeypatch.setenv("ISAAC_TEST_MODELS", str(tmp_path))
    with pytest.raises(FileNotFoundError, match="needs local models"):
        exp_proto_sag.fixture_path()


def test_measures_final_position_and_last_second_drift():
    from src.script import exp_proto_sag

    positions = [0.19] * 240 + [0.299] * 59 + [0.29902]
    result = exp_proto_sag.settled_metrics(positions, 0.3)
    assert result["droop_mm"] == pytest.approx(0.98)
    assert result["drift_mm"] == pytest.approx(0.02)

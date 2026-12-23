from src.script import exp_jetbot_control_ceiling as experiment


def test_converted_jetbot_path(monkeypatch, tmp_path):
    monkeypatch.setenv("ISAAC_TEST_MODELS", str(tmp_path))
    assert experiment.model_path() == tmp_path / "converted" / "jetbot-4.2.xml"

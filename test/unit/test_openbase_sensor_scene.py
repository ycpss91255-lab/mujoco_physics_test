import pytest

from src.script import exp_openbase_sensor_scene as scene
from src.script.common import schema


def test_acceptance_rejects_wrong_geometry_and_missed_sensor_ticks():
    samples = [
        {"tick": 0, "valid": True, "error_m": 0.001},
        {"tick": 2, "valid": True, "error_m": 0.002},
        {"tick": 4, "valid": True, "error_m": 0.003},
    ]
    report = scene.acceptance(samples, frames=6, hz=30, tolerance_m=0.01)
    assert report["pass"]
    assert report["max_error_m"] == pytest.approx(0.003)
    bad = [samples[0], {"tick": 4, "valid": True, "error_m": 0.02}]
    report = scene.acceptance(bad, frames=6, hz=30, tolerance_m=0.01)
    assert not report["checks"]["cadence"]
    assert not report["checks"]["geometry"]
    assert not report["pass"]


def test_openbase_sensor_scene(tmp_path):
    if scene.hosted_or_missing():
        pytest.skip("needs local models")
    result = scene.run(12)
    schema.write(tmp_path / "result.json", result)
    assert result["measurements"]["robot"]["hinge_joints"] == 27
    assert result["pass"], result["measurements"]["sensors"]

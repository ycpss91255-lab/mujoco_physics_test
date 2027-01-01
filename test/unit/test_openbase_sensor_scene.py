import pytest

from src.script import exp_openbase_sensor_scene as scene
from src.script.common import schema


def test_scene_requires_local_models():
    assert getattr(scene, "REQUIRES_LOCAL_MODELS", None) is True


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


def test_recording_tracks_simulation_ticks():
    import json
    from pathlib import Path

    results = Path(__file__).resolve().parents[1] / "results"
    manifest = json.loads((results / "artifacts/163-openbase-sensors.source-frames.json").read_text())
    result = json.loads((results / "163-openbase-sensor-scene.json").read_text())
    assert "run_env" in result and "run_env" in manifest
    assert manifest["run_env"] == result["run_env"]
    assert {"mujoco", "image", "gpu", "renderer", "load_before", "load_after"} <= result["run_env"].keys()
    assert "renderer" not in result["measurements"]
    frames = manifest["frames"]
    assert len(frames) == result["params"]["ticks"] == 240
    assert manifest["fps"] == 60
    for name, sensor in result["measurements"]["sensors"].items():
        samples = {row["tick"]: row["sha256"] for row in sensor["samples"]}
        stride = manifest["fps"] // sensor["target_sim_hz"]
        for i, frame in enumerate(frames):
            tick = i - i % stride
            assert frame["sensor_payloads"][name] == {"tick": tick, "sha256": samples[tick]}


def test_geometry_and_measurement_have_distinct_line_styles(monkeypatch, tmp_path):
    from tools import openbase_sensor_evidence as evidence

    plots = []
    monkeypatch.setattr(evidence, "render", lambda plot, *_: plots.append(plot))
    sensors = {kind: {"samples": []} for kind in ("lidar", "depth", "rgb")}
    evidence.charts({"measurements": {"sensors": sensors}}, tmp_path)
    assert len(plots) == 3
    for plot in plots:
        assert [line.linestyle for line in plot.series] == ["-", "--"]

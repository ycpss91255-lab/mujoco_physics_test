"""Opt-in integration tests exercising the same entry points as the experiment runner."""
import os

import pytest

if not os.environ.get("PHYSICS_IMAGE"):
    pytest.skip("requires the pinned MuJoCo image", allow_module_level=True)

from src.script.common import experiments


@pytest.mark.parametrize("item", ["P0", "A-212", "A-227", "A-189", "A-216",
                                  "A-219", "B-215", "B-220", "B-218"])
def test_experiment(item):
    params, data = experiments.RUNNERS[item]()
    assert params["gravity"] == 9.81
    assert data
    grades = experiments.grade(item, params, data)
    assert not [row for row in grades if row["pass"] is False]
    if item == "B-218":
        baseline = data["default_contact_control"]
        assert baseline["payload_carried"]
        assert baseline["lag_m"] > 1.10 * baseline["predicted_slip_m"]


def test_sag_time_series_preserves_endpoints():
    params, measurements = experiments.RUNNERS["A-212"]()
    lanes = measurements["points"] + measurements["damping_control"]["points"]
    for lane in lanes:
        assert "time_series" in lane
        series = lane["time_series"]
        times = series["sim_time_s"]
        displacement = series["joint_displacement_m"]
        assert len(times) == len(displacement) <= 500
        assert times[0] == displacement[0] == 0
        assert times[-1] == pytest.approx(params["sim_time_s"])
        assert all(a < b for a, b in zip(times, times[1:]))
        assert times[1] == lane["dt_s"]
        assert displacement[-1] == lane["settled_position_m"]
        assert series["mg_over_k_m"] == pytest.approx(lane["predicted_mm"] / 1000)


def test_matched_cli_writes_informational_result(tmp_path, monkeypatch):
    import json
    import sys

    monkeypatch.setenv("PHYSICS_GIT_SHA", "unit-test")
    output = tmp_path / "A-189.json"
    monkeypatch.setattr(sys, "argv", ["exp_revolute_gain_scaling.py", "--isaac-matched", "--out", str(output)])
    assert experiments.main("A-189") == 0
    value = json.loads(output.read_text())
    assert value["params"]["lane"] == "isaac-matched"
    assert value["measurements"]["cases"]
    assert not any(row["pass"] is not None for row in value["laws"])

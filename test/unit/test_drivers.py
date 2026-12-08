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

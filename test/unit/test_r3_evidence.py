import json
from pathlib import Path

import pytest

from src.script.common import laws


def result(item):
    return json.loads(Path(f"test/results/{item.lstrip('#')}.json").read_text())


@pytest.mark.parametrize(("item", "path"), [
    ("P0", "pairs"), ("A-212", "damping_control.points"),
    ("A-227", "chain.per_joint"), ("A-189", "cases"),
    ("A-216", "stiffness_sweep"), ("A-219", "effort_clamp.points"),
    ("B-215", "lanes.0.shapes"), ("B-220", "lanes"),
    ("B-218", "pairs"), ("C-221", "lanes"), ("C-229", "revolute"),
    ("D1", "points"), ("D2", "points"), ("D1-viz", "frames"),
    ("#209", "parts"), ("#94", "bodies"),
])
def test_missing_prescribed_case_fails(item, path):
    record = result(item)
    data = record["measurements"]
    rows = data
    for key in path.split("."):
        rows = rows[int(key)] if isinstance(rows, list) else rows[key]
    rows.pop()
    assert any(row["id"] == "incomplete_evidence" and row["pass"] is False
               for row in laws.grade(item, record["params"], data))


@pytest.mark.parametrize(("item", "path", "field"), [
    ("B-220", ("lanes", 0), "plate_fixed_axes_max_error"),
    ("D1", ("points", 0, "cube"), "contact_backoff_mm"),
    ("D2", ("points", 0, "payload"), "final_z_m"),
])
def test_missing_measurement_fails(item, path, field):
    record = result(item)
    data = record["measurements"]
    row = data
    for key in path:
        row = row[key]
    row.pop(field, None)
    assert any(check["pass"] is False for check in laws.grade(item, record["params"], data))


def test_p0_uses_full_travel():
    record = result("P0")
    data = record["measurements"]
    point = next(p for p in data["pairs"] if p["recipe"] == "teleport")
    point["payload_travel_m"] = 0.06 * point["plate_travel_m"]
    assert any(row["id"].startswith("teleport_") and row["pass"] is False
               for row in laws.grade("P0", record["params"], data))


def test_payload_regime_uses_pitch_while_supported():
    assert laws.payload_regime(3) == "slide"
    assert laws.payload_regime(11) == "tip"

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
    ("D2", ("points", 0), "stable"),
    ("C-229", ("revolute", 0), "peak_ref_rad"),
    ("A-189", ("cases", 0), "stored_bias_K"),
    ("D1-viz", ("frames", 0), "marker_edge_px"),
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


def test_committed_carry_trace_contains_tipping_and_all_boundary_events():
    data = result("B-218")["measurements"]
    assert data["payload_width_m"] == data["payload_height_m"] == 0.2
    cases = [p for p in data["pairs"] if p["mu"] == 1]
    assert any(p["regime_pitch_deg"] > 10 for p in cases)
    for row in data["pairs"]:
        events = row["travel_history"]
        assert set(events) >= {"full_footprint_loss", "top_contact_loss", "first_fall", "final_excursion"}
        assert events["final_excursion"]["time_s"] == 5


def test_pose_overwrite_lands_on_next_command():
    data = result("B-215")["measurements"]
    assert all(p["max_position_error_m"] < 1e-9
               for lane in data["lanes"] for p in lane["shapes"])


def test_visual_gap_is_calibrated_from_two_edges_in_one_sample():
    data = result("D1-viz")["measurements"]
    frames = [p for p in data["frames"] if 2.5 <= p["t_s"] <= 4.98]
    for row in frames:
        assert row["t_s"] == pytest.approx(row["sample_id"] * row["sample_dt_s"])
        gap = row["marker_edge_px"] - row["plate_edge_px"]
        assert gap >= 10 if row["k"] == 1e4 else abs(gap) <= 2


def test_effort_uses_backend_telemetry():
    rows = result("A-219")["measurements"]["effort_clamp"]["points"]
    assert {row["effort_source"] for row in rows} == {"qfrc_actuator"}


def test_p0_records_zero_teleport_prediction():
    rows = result("P0")["measurements"]["pairs"]
    assert all(row["predicted_payload_travel_m"] == 0 for row in rows if row["recipe"] == "teleport")


def test_d1_backoff_ignores_producer_prediction():
    record = result("D1")
    data = record["measurements"]
    for point in data["points"]:
        point["cube"]["predicted_backoff_mm"] = 100
    checks = laws.grade("D1", record["params"] | {"cube_damping_N_s_per_m": 0.2}, data)
    assert [row["id"] for row in checks if not row["pass"]] == ["backoff_3", "backoff_7"]
    data["points"][0]["cube"]["contact_backoff_mm"] = 100
    assert next(row for row in laws.grade("D1", record["params"], data)
                if row["id"] == "backoff_0")["pass"] is False


def test_carry_trace_separates_edge_loss_from_post_edge_tumbling():
    trace = laws.CarryTrace(1, 0.1, 0.8, 0.7)
    for time, lag, z, pitch, touching in (
        (1, 0.7, 0.8, 2, True),
        (2, 0.91, 0.8, 4, True),
        (3, 1.01, 0.79, 35, False),
        (4, 1.1, 0.78, 65, False),
    ):
        trace.observe(dict(time_s=time, center_lag_m=lag, payload_z_m=z,
                           payload_travel_m=time * 0.1, pitch_deg=pitch), touching)
    assert trace.regime_pitch_deg == 4
    assert laws.payload_regime(trace.regime_pitch_deg) == "slide"
    assert trace.supported_displacement_m == 0.1
    assert [trace.events[key]["time_s"] for key in
            ("full_footprint_loss", "top_contact_loss", "first_fall", "final_excursion")] == [2, 3, 4, 4]


def test_carry_events_are_relative_to_carrier_motion_start():
    def replay(motion_start_s):
        trace = laws.CarryTrace(1, 0.1, 0.8, 0.7, motion_start_s=motion_start_s)
        for elapsed, lag, z, pitch, touching in (
            (0, 0, 0.8, 0, True),
            (2, 0.91, 0.8, 4, True),
            (3, 1.01, 0.79, 35, False),
            (4, 1.1, 0.78, 65, False),
            (5, 1.2, 0.77, 70, False),
        ):
            sample = dict(time_s=motion_start_s + elapsed, center_lag_m=lag,
                          payload_travel_m=elapsed * 0.1, payload_z_m=z, pitch_deg=pitch)
            normalized = trace.observe(sample, touching)
            assert normalized["time_s"] == elapsed
            assert sample["time_s"] == motion_start_s + elapsed
        return trace.events, laws.payload_regime(trace.regime_pitch_deg)

    settled, regime = replay(1)
    assert (settled, regime) == replay(0)
    assert regime == "slide"
    assert {name: event["time_s"] for name, event in settled.items()} == {
        "full_footprint_loss": 2, "top_contact_loss": 3, "first_fall": 4, "final_excursion": 5,
    }

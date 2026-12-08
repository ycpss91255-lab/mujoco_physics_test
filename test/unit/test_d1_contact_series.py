import json
from pathlib import Path

import pytest


def test_d1_result_records_paired_contact_series():
    result = json.loads((Path(__file__).resolve().parents[1] / "results/D1.json").read_text())
    for point in result["measurements"]["points"]:
        assert "contact_series" in point
        series = point["contact_series"]
        dt = point["dt_s"]
        ticks = series["sweep_ticks"]
        stride = series["stride_steps"]
        assert 1 <= stride
        assert 2 <= len(ticks) <= 850
        assert ticks == sorted(set(ticks))
        assert all(b - a == stride for a, b in zip(ticks[:-2], ticks[1:-1]))
        assert 0 < ticks[-1] - ticks[-2] <= stride
        assert series["contact_window_s"] == [series["sim_time_s"][0], series["sim_time_s"][-1]]
        warmup = round(result["params"]["warmup_s"] / dt)
        assert series["sim_time_s"] == pytest.approx([(warmup + tick) * dt for tick in ticks])
        assert len(series["control_lag_mm"]) == len(series["cube_lag_mm"]) == len(ticks)
        assert len(series["contact_normal_force_N"]) == len(ticks)
        assert min(series["contact_normal_force_N"]) >= 0
        assert max(series["contact_normal_force_N"]) > 0
        first, stop = series["steady_window_s"]
        assert first == pytest.approx((warmup + ticks[0] + round(0.5 / dt)) * dt)
        assert stop == pytest.approx((warmup + round(result["params"]["sweep_s"] / dt)) * dt)
        assert first < stop
        assert series["predicted_lag_mm"] == point["control"]["predicted_lag_mm"]
        assert series["predicted_backoff_mm"] == point["cube"]["predicted_backoff_mm"]

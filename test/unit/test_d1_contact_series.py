import json
from pathlib import Path

import pytest


def test_push_pairs_decimated_contact_steps(monkeypatch):
    pytest.importorskip("mujoco")
    from src.script.common import interaction

    def trial(*args, with_cube=True, contact_forces=None, **kwargs):
        if with_cube and contact_forces is not None:
            contact_forces.update({2: 4.0, 21: 5.0})
        return {"dt_s": 0.001}, {}, list(range(30)) if with_cube else [-1] * 30, 12, 20

    monkeypatch.setattr(interaction, "trial", trial)
    point = interaction.push_point(10000, "FF")
    assert "contact_series" in point
    series = point["contact_series"]
    assert series["sweep_ticks"] == [2, 11, 20, 21]
    assert series["control_lag_mm"] == [-1] * 4
    assert series["cube_lag_mm"] == [2, 11, 20, 21]
    assert series["contact_normal_force_N"] == [4, 0, 0, 5]
    assert series["steady_window_s"] == pytest.approx([1.012, 1.020])
    assert series["predicted_lag_mm"] == 0


def test_d1_result_records_paired_contact_series():
    result = json.loads((Path(__file__).resolve().parents[1] / "results/D1.json").read_text())
    assert result["driver"] == "tools/sweep_d1_backoff.py"
    assert result["run_env"]["renderer"] == "none"
    sweep = result["measurements"]["backoff_investigation"]["sweep"]
    assert len(sweep) == 37
    assert all("contact_series" not in row for row in sweep)
    assert len(result["measurements"]["points"]) == 8
    for point in result["measurements"]["points"]:
        assert "contact_series" in point
        series = point["contact_series"]
        dt = point["dt_s"]
        ticks = series["sweep_ticks"]
        stride = series["stride_steps"]
        assert (stride - 1) * dt < 1 / 120 <= stride * dt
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


def test_d1_contact_charts(tmp_path, monkeypatch):
    pytest.importorskip("mujoco")
    pytest.importorskip("matplotlib")
    from tools import d1_evidence

    monkeypatch.chdir(tmp_path)
    result = Path("test/results/D1.json")
    result.parent.mkdir(parents=True)
    result.write_bytes((Path(__file__).resolve().parents[1] / "results/D1.json").read_bytes())
    assets = Path("doc/experiments/charts/assets")
    assets.mkdir(parents=True)
    monkeypatch.setattr("sys.argv", ["d1_evidence"])
    monkeypatch.setattr(d1_evidence, "chart", lambda rows, out: None)
    d1_evidence.main()
    for lane in ("noFF", "FF"):
        path = assets / f"D1-contact-{lane}.png"
        assert path.is_file()
        assert path.read_bytes().startswith(b"\x89PNG")

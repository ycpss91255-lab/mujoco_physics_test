import pytest

pytest.importorskip("mujoco")

from src.script.common import interaction, laws


@pytest.mark.parametrize("lane", ["noFF", "FF"])
def test_push_point_reports_paired_window_errors(monkeypatch, lane):
    k = 10_000
    ramp = laws.ramp_lag_mm(0.4, 1, k)
    backoff = laws.push_backoff_mm(0.5, 1, 0.2, 0.4, k)
    prediction = ramp if lane == "noFF" else 0

    def trial(*args, with_cube=True, **kwargs):
        baseline = [999, prediction + 1, prediction + 2, prediction + 3, prediction + 4, 999]
        errors = [value + backoff * i for i, value in enumerate(baseline)] if with_cube else baseline
        return {"dt_s": 0.001}, {}, errors, 1, 5

    monkeypatch.setattr(interaction, "trial", trial)
    point = interaction.push_point(k, lane)
    lag = point["control"]
    cube = point["cube"]
    assert lag["predicted_lag_mm"] == prediction
    assert lag.get("absolute_error_mm") == pytest.approx(2.5)
    if prediction:
        assert lag["relative_error"] == pytest.approx(2.5 / prediction)
    else:
        assert lag["relative_error"] is None
    assert lag["window_spread_mm"] == pytest.approx(3)
    assert cube["absolute_error_mm"] == pytest.approx(1.5 * backoff)
    assert cube["relative_error"] == pytest.approx(1.5)
    assert cube["window_spread_mm"] == pytest.approx(3 * backoff)
    assert cube["window_means_mm"] == pytest.approx([backoff * i for i in range(1, 5)])
    assert point["window_edges_s"] == pytest.approx([0.001, 0.002, 0.003, 0.004, 0.005])
    assert cube.get("within_relative_target") is False


def test_sweep_rebuilds_d1(monkeypatch):
    import json
    from pathlib import Path
    from tools import sweep_d1_backoff as sweep

    source = json.loads(Path("test/results/D1.json").read_text())
    baseline = [{k: v for k, v in p.items() if k != "contact_series"}
                for p in source["measurements"]["points"]]
    rows = [p | {"force_balance": {}} for p in baseline]
    monkeypatch.setenv("PHYSICS_GIT_SHA", "producer")
    assert hasattr(sweep, "build_result")
    points = [p | {"contact_series": {"sim_time_s": [1.0]}} for p in baseline]
    record = sweep.build_result([p | {"force_balance": {}} for p in points])
    assert record["git_sha"] == "producer"
    assert record["measurements"]["backoff_investigation"]["sweep"] == rows
    assert record["measurements"]["points"] == points
    assert record["pass"] is False
    assert [law["id"] for law in record["laws"] if not law["pass"]] == ["backoff_3", "backoff_7"]


def test_d1_replay_uses_high_gain_metrics():
    from tools import record_law_videos as video
    from tools import d1_evidence as sweep

    assert hasattr(sweep, "replay_case")
    case, metrics = sweep.replay_case()
    assert case.trial == 6
    assert len(video.case_times(case)) == 420
    assert all(path.startswith("points.3.") for path in metrics.values())


def test_d1_chart_selects_only_default_contact():
    from tools import d1_evidence as sweep

    assert hasattr(sweep, "select")
    contact = dict(condim=3, dt_scale=1, solref=[.004, 1], solimp=[.99, .9999, .001])
    row = dict(stiffness=10**7, drive_lane="noFF", plate_contact=contact)
    other = row | {"plate_contact": contact | {"solref": [.004, 2]}}
    assert sweep.select([other, row], 10**7) is row

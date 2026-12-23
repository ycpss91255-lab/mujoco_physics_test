import pytest

from src.script import exp_d455_render_cost as bench
from src.script.exp_d455_limiter import Readers, delivery, frame_statistics


def test_limiter_sleeps_only_for_the_current_update_budget():
    assert [bench.pace_remaining_ns(0, elapsed, 60)
            for elapsed in (4_000_000, 22_000_000, 4_000_000)] == [12_666_667, 0, 12_666_667]
    assert bench.pace_remaining_ns(0, 4_000_000, None) == 0


def test_polling_counts_rereads_and_fresh_delivery_uses_generations():
    assert delivery([1, 1, 2, 2, 3, 3], 0.1) == {
        "polls": 6, "fresh": 3, "stale": 3, "missed": 0, "poll_hz": 60, "fresh_hz": 30,
    }


def test_slowest_interval_is_attributed_to_the_starting_tick():
    stats = frame_statistics([
        (0, 1_000_000, 0, 0, 15_000_000, 0, 1),
        (16_000_000, 1_000_000, 3_000_000, 50_000_000, 0, 1_000_000, 2),
        (76_000_000, 0, 0, 0, 0, 0, 2),
    ])
    assert stats["over_50_ms"] == 1
    assert stats["slowest"][0] == {
        "index": 1, "wall_ms": 60,
        "stages_ms": {"physics": 1, "render": 3, "readback": 50, "cap": 0, "publish": 1, "other": 5},
        "largest_stage": "readback",
    }


def test_staged_limiter_samples_startup_and_delivery():
    path = bench.profile_path()
    if not path.is_file():
        pytest.skip("needs local models: staged D455 camera_bench.py")
    pytest.importorskip("mujoco")
    timing = {"frames": []}
    with Readers() as readers:
        bench.run(bench.load_profile(path), 1, "depth-rgb", 2, 4, timing=timing,
                  cap_hz=60, publish=readers.publish)
    assert readers.generation == 2
    assert all(row[4] > 0 for row in timing["frames"][1::2])
    assert all(readers.samples.values())
    blocking = [generation for _, generation in readers.samples["blocking"]]
    assert blocking == sorted(set(blocking))
    assert timing["entered_ns"] < timing["model_ready_ns"] < timing["context_ready_ns"] < timing["first_valid_ns"]
    assert [row[-1] for row in timing["frames"]] == [1, 1, 2, 2]
    assert all(row[1] > 0 for row in timing["frames"])
    assert all(row[2] > 0 and row[3] > 0 for row in timing["frames"][::2])
    assert all(row[2] == row[3] == 0 for row in timing["frames"][1::2])


def test_external_polling_counts_missed_and_stale_generations():
    observed = delivery([1, 1, 4, 4, 5], 0.1)
    assert observed.get("missed") == 2
    assert observed["stale"] == 2


def test_sleep_bounds_exclude_publication_and_ignore_unslept_ticks():
    stats = frame_statistics([
        (0, 1_000_000, 0, 0, 15_800_000, 100_000, 1),
        (16_920_000, 1_000_000, 0, 0, 0, 0, 1),
        (18_000_000, 1_000_000, 0, 0, 2_000_000, 0, 1),
    ])
    assert stats.get("noncapture_sleep") == {
        "count": 1, "median_requested_ns_bounds": [15_646_667, 15_666_667],
        "median_actual_ns": 15_800_000,
        "median_overshoot_ns_bounds": [133_333, 153_333],
    }


def test_load_gate_retries_both_endpoints_and_reports_launch_spread(tmp_path, monkeypatch):
    import json
    from pathlib import Path
    from src.script import exp_d455_limiter as limiter

    readings = iter([33, 21, 34] + [32, 18] * 15)
    read = Path.read_text
    monkeypatch.setattr(Path, "read_text", lambda path: str(next(readings))
                        if path == Path("/proc/loadavg") else read(path))
    monkeypatch.setattr(limiter.time, "sleep", lambda seconds: None)
    rates = iter([99] + [rate for rate in (16, 20, 18, 19, 17) for _ in limiter.ARMS])

    def launch(command, **kwargs):
        rate = next(rates)
        Path(command[3]).write_text(json.dumps({
            "arm": command[5], "app_wall_hz": rate, "capture_hz": rate / 2,
            "samples": [[0], [1_000_000], [34_333_000]] if command[5] == "uncapped" else [[0], [1_000_000]],
            "run_env": {"renderer": "test", "mujoco": "test"},
        }))

    monkeypatch.setattr(limiter.subprocess, "run", launch)
    output = tmp_path / "result.json"
    limiter.suite(output)
    result = json.loads(output.read_text())
    assert len(result["runs"]) == 15
    prediction = result.get("cap_prediction", {})
    assert prediction.get("by_round_hz") == pytest.approx([40] * 5)
    assert prediction["median_hz"] == pytest.approx(40)
    assert prediction["residual_hz"] == pytest.approx(22)
    assert result["ranges"]["capped"]["app_wall_hz"] == {
        "min": 16, "median": 18, "max": 20, "spread": 4}
    assert result["ranges"]["restored"]["capture_hz"]["spread"] == 2
    env = result["run_env"]
    assert (env["load_before"], env["load_after"]) == (32, 18)
    assert len(env["attempts"]) == 17
    assert [attempt["accepted"] for attempt in env["attempts"][:3]] == [False, False, True]


def test_load_gate_exhaustion_stops_before_launch(tmp_path, monkeypatch):
    from pathlib import Path
    from src.script import exp_d455_limiter as limiter

    waits = []
    monkeypatch.setattr(Path, "read_text", lambda path: "33")
    monkeypatch.setattr(limiter.time, "sleep", waits.append)
    monkeypatch.setattr(limiter.subprocess, "run", lambda *a, **kw: pytest.fail("overloaded launch"))
    with pytest.raises(RuntimeError, match="load"):
        limiter.suite(tmp_path / "result.json")
    assert len(waits) == 5


def test_limiter_charts_require_five_complete_rounds(tmp_path, monkeypatch):
    import json
    from tools import d455_limiter_charts as charts

    result = tmp_path / "result.json"
    result.write_text(json.dumps({"runs": [{"arm": arm, "repeat": repeat}
                                           for repeat in (1, 2, 3, 4, 4)
                                           for arm in ("capped", "uncapped", "restored")]}))
    with pytest.raises(ValueError, match="complete"):
        charts.plot(result, tmp_path)

    rendered = {}
    monkeypatch.setattr(charts, "render", lambda chart, title, output: rendered.update({chart.name: chart}))
    reader = {"fresh_hz": 9, "poll_hz": 60}
    runs = [{"arm": arm, "repeat": repeat, "app_wall_hz": 15 + repeat, "capture_hz": 9,
             "readers": {"latest": reader, "blocking": reader}, "samples": [[0], [10]],
             "cold": {"first_valid_ms": 20}, "warm": {"first_valid_ms": 10}}
            for repeat in range(1, 6) for arm in ("capped", "uncapped", "restored")]
    result.write_text(json.dumps({"runs": runs}))
    charts.plot(result, tmp_path)
    assert rendered["launches"].series[0].y == (16, 17, 18, 19, 20)


@pytest.mark.parametrize("path", [
    "test/results/154-d455-limiter-stalls.json",
    "test/results/artifacts/154-d455-limiter-stalls.source-frames.json",
])
def test_rc2_evidence_records_locked_environment(path):
    import json
    from pathlib import Path

    env = json.loads(Path(path).read_text())["run_env"]
    assert env.get("image") == (
        "ghcr.io/ycpss91255-lab/mujoco:v0.1.0-rc2@sha256:"
        "ceb0eb1d04a5e0c07c2b9e7a963ba88fb2b5086d1eceaf5e9d03339d98f7266c"
    )
    assert env["mujoco"] == "3.12.0"
    assert env["renderer"] == "D3D12 (NVIDIA GeForce RTX 5070 Ti)"
    assert min(env["load_before"], env["load_after"]) >= 0

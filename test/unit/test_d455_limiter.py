import pytest

from src.script import exp_d455_render_cost as bench
from src.script.exp_d455_limiter import delivery, frame_statistics


def test_limiter_sleeps_only_for_the_current_update_budget():
    assert [bench.pace_remaining_ns(0, elapsed, 60)
            for elapsed in (4_000_000, 22_000_000, 4_000_000)] == [12_666_667, 0, 12_666_667]
    assert bench.pace_remaining_ns(0, 4_000_000, None) == 0


def test_polling_counts_rereads_and_fresh_delivery_uses_generations():
    assert delivery([1, 1, 2, 2, 3, 3], 0.1) == {
        "polls": 6, "fresh": 3, "stale": 3, "poll_hz": 60, "fresh_hz": 30,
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
        "stages_ms": {"physics": 1, "render": 3, "readback": 50, "cap": 0, "poll": 1, "other": 5},
        "largest_stage": "readback",
    }


def test_staged_limiter_samples_startup_and_delivery():
    path = bench.profile_path()
    if not path.is_file():
        pytest.skip("needs local models: staged D455 camera_bench.py")
    pytest.importorskip("mujoco")
    timing = {"frames": []}
    bench.run(bench.load_profile(path), 1, "depth-rgb", 2, 4, timing=timing, cap_hz=None)
    assert timing["entered_ns"] < timing["model_ready_ns"] < timing["context_ready_ns"] < timing["first_valid_ns"]
    assert [row[-1] for row in timing["frames"]] == [1, 1, 2, 2]
    assert all(row[1] > 0 for row in timing["frames"])
    assert all(row[2] > 0 and row[3] > 0 for row in timing["frames"][::2])
    assert all(row[2] == row[3] == 0 for row in timing["frames"][1::2])

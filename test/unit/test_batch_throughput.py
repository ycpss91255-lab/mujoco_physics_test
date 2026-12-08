import subprocess
import sys

import pytest


MODULE = "src.script.exp_batch_throughput"


def test_cli_describes_all_cpu_modes():
    completed = subprocess.run(
        [sys.executable, "-m", MODULE, "--help"], capture_output=True, text=True,
    )
    assert completed.returncode == 0, completed.stderr
    assert all(mode in completed.stdout for mode in ("solo", "packed", "parallel"))


def test_local_model_repeatability():
    import os

    if os.environ.get("GITHUB_ACTIONS") == "true":
        pytest.skip("needs local models on a MuJoCo NUC")
    from src.script.exp_batch_throughput import MODEL_CASES, model_path, run_trial

    if not all(model_path(case).is_file() for case in MODEL_CASES):
        pytest.skip("needs local models under ISAAC_TEST_MODELS")
    pytest.importorskip("mujoco")
    cases = ("jetbot-position", "franka-baseline")
    solo = run_trial("solo", cases, 2)
    packed = run_trial("packed", cases, 2)
    parallel = run_trial("parallel", cases, 2)
    assert solo["digests"] == packed["digests"] == parallel["digests"]
    assert [len(trial["startup_s"]) for trial in (solo, packed, parallel)] == [2, 1, 2]


def test_digest_preserves_float_bits_and_ignores_key_order():
    from src.script.exp_batch_throughput import digest

    assert digest({"x": 0.0, "y": 2}) == digest({"y": 2, "x": 0.0})
    assert digest({"x": 0.0}) != digest({"x": -0.0})


def test_chart_uses_each_trial_in_order():
    from tools.plot_results import charts

    trials = [
        {"mode": mode, "repeat": repeat, "wall_s": duration}
        for repeat, times in enumerate(((4, 2, 1), (3, 2, 1)), start=1)
        for mode, duration in zip(("solo", "packed", "parallel"), times)
    ]
    chart, = charts({"item": "#162", "measurements": {"trials": trials}})
    assert [(line.label, line.x, line.y) for line in chart.series] == [
        ("solo", (1, 2), (4, 3)),
        ("packed", (1, 2), (2, 2)),
        ("parallel", (1, 2), (1, 1)),
    ]

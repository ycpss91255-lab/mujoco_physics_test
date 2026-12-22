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
        pytest.skip("needs local models")
    from src.script.exp_batch_throughput import MODEL_CASES, model_path, run_trial, shared_trials

    if not all(model_path(case).is_file() for case in MODEL_CASES):
        pytest.skip("needs local models under ISAAC_TEST_MODELS")
    pytest.importorskip("mujoco")
    cases = ("jetbot-position", "jetbot-velocity", "jetbot-effort", "franka-baseline", "franka-one-substep")
    solo = run_trial("solo", cases, 2)
    packed = run_trial("packed", cases, 2)
    parallel = run_trial("parallel", cases, 2)
    assert solo["digests"] == packed["digests"] == parallel["digests"]
    rows = shared_trials()
    assert [(row["case"], row["multipliers"]) for row in rows] == [
        (case, gains) for case in cases for gains in ([1, 1], [1, 2])
    ]
    for row in rows:
        first, second = row["comparisons"]
        assert first["solo_sha256"] == solo["robot"][row["case"]]["state_sha256"]
        assert (first["solo_sha256"] == second["solo_sha256"]) == (row["multipliers"] == [1, 1])
        for lane in row["comparisons"]:
            assert lane["identical"] == (lane["shared_sha256"] == lane["solo_sha256"])
    assert [len(trial["startup_s"]) for trial in (solo, packed, parallel)] == [5, 1, 2]
    assert all(packed["model_load_s"][case] > 0 for case in cases)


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


def test_chart_filename(tmp_path, monkeypatch):
    import json
    from tools import plot_results

    source = tmp_path / "162.json"
    source.write_text(json.dumps({"item": "#162", "measurements": {
        "trials": [{"mode": "solo", "repeat": 1, "wall_s": 2}]}}))
    paths = []
    monkeypatch.setattr(plot_results, "render", lambda plot, title, path: paths.append(path.name))
    plot_results.main([str(source), "--out-dir", str(tmp_path)])
    assert paths == ["162-wall-time.png"]


def test_shared_model_and_mjx_lanes(monkeypatch):
    from src.script import exp_batch_throughput as batch

    assert hasattr(batch, "shared_trials")
    monkeypatch.setattr(batch, "package_version", lambda name: None)
    assert batch.mjx_sag() == {"status": "N/A", "missing": ["jax", "mujoco-mjx"]}


def test_mjx_sag_agreement():
    pytest.importorskip("jax")
    pytest.importorskip("mujoco.mjx")
    from src.script.exp_batch_throughput import mjx_sag

    measured = mjx_sag()
    assert measured["repeat_identical"]
    assert measured["max_mjx_solo_error_m"] < 1e-12
    assert measured["max_native_error_m"] < 1e-12
    assert measured["settled_m"] == pytest.approx([0.2999019] * 4)
    assert measured["warm_cases_per_s"] > 0


def test_six_jetbots_and_shared_controls():
    from src.script import exp_batch_throughput as batch

    modes = ("jetbot-position", "jetbot-velocity", "jetbot-effort")
    assert getattr(batch, "SIX", ()) == (*modes, *(case + "-cg" for case in modes))
    assert set(batch.SHARED) == {*modes, "franka-baseline", "franka-one-substep"}

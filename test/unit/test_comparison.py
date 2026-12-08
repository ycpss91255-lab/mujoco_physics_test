from tools.compare import observation


def test_observation():
    assert observation({"predicted": 10, "observed": 9, "pass": False}) == "9 (-10.0%) ✘"
    assert observation({"pass": None, "tolerance": "missing"}) == "N/A (missing)"


def test_matched_relative_deviation():
    from tools.compare import deviation

    assert deviation(4, 5) == "-20.0%"
    assert deviation(0, 0) == "0.0%"
    assert deviation(1, 0) == "undefined (zero reference)"


def test_three_engine_rollup():
    from tools.compare import report

    rendered = report({}, "test host", peer={}, peer_sha="sample-peer")
    assert "| Isaac 6.2.0 | Gazebo (dartsim) | MuJoCo 3.12 |" in rendered
    assert "sample-peer" in rendered
    assert "Behavioral agreement" in rendered


def test_matched_angular_storage_is_reported_in_si():
    import pytest

    from tools.compare import _matched_measurements
    from tools.isaac_adapter import adapt

    gains = _matched_measurements(adapt("A-189"))
    assert gains["cases[import_path,hinge,800].stored_K"] == pytest.approx(800)
    assert gains["cases[drive_limits,slide,800].stored_K"] == pytest.approx(800)


def test_matched_push_keeps_drive_lane_in_case_key():
    from tools.compare import _matched_measurements

    def measured(lane):
        return _matched_measurements(dict(item="D1", engine="gazebo", measurements=dict(
            points=[dict(stiffness=10000, drive_lane=lane, control=dict(max_lag_mm=4))])))

    assert measured("FF") != measured("noFF")
    assert measured("FF")["points[10000,FF].control.max_lag_mm"] == 4


def test_isaac_visual_verdict_uses_trace_lag():
    from tools.compare import _isaac_viz, _grades, _status
    from tools.isaac_adapter import load_reference

    raw = load_reference("D1-viz")
    visual = _isaac_viz(raw)
    checks = _grades(visual)
    assert _status(checks) == "FAIL"
    assert any(key.startswith("lag_") and row["pass"] is False
               for key, row in checks.items())
    assert checks["gap"]["pass"] is None
    raw["per_k"]["k1e4"]["frames"].pop()
    assert _grades(_isaac_viz(raw))["incomplete_evidence"]["pass"] is False


def test_report_uses_committed_peer_drive_forms(tmp_path):
    import json

    from tools.compare import _load_peer_matched, _matched_table

    def record(droop, engine="gazebo"):
        return dict(item="A-212", engine=engine, measurements=dict(
            points=[dict(stiffness_N_per_m=5000, droop_mm=droop)]))

    for subdir, droop in (("", 99), ("native-spring", 11), ("explicit-pd", 12)):
        directory = tmp_path / subdir
        directory.mkdir(exist_ok=True)
        (directory / "A-212.json").write_text(json.dumps(record(droop)))
    (tmp_path / "A-227.json").write_text(json.dumps(record(14) | {"item": "A-227"}))

    peer = _load_peer_matched(tmp_path)
    lines = []
    _matched_table(lines, record(10, "isaac"), record(13, "mujoco"), peer["A-212"], "A-212")
    assert "| Gazebo native spring (Δ vs Isaac) | Gazebo explicit PD (Δ vs Isaac) |" in "\n".join(lines)
    assert "| points[5000].droop_mm | 10 | 11 (+10.0%) | 12 (+20.0%) | 13 (+30.0%) |" in lines
    assert list(peer["A-227"]) == ["Gazebo"]

    (tmp_path / "native-spring" / "A-212.json").unlink()
    peer = _load_peer_matched(tmp_path)
    assert list(peer["A-212"]) == ["Gazebo explicit PD"]


def test_matched_unstable_rows_have_diagnostics_and_no_deviation():
    from tools.compare import _matched_table

    def record(engine, stable):
        return dict(item="A-212", engine=engine, measurements=dict(
            points=[dict(stiffness_N_per_m=5000, droop_mm=99 if not stable else 10,
                         stable=stable)]))

    lines = []
    _matched_table(lines, record("isaac", True), record("mujoco", False), {}, "A-212")
    table = "\n".join(lines)
    assert "Solver diagnostics" in table
    assert "unstable (raw 99)" in table
    assert "890.0%" not in table


def test_matched_case_keys_keep_profile_and_damping():
    from tools.compare import _matched_measurements

    record = dict(item="A-212", engine="mujoco", measurements=dict(points=[
        dict(stiffness_N_per_m=1e6, damping_factor=d, droop_mm=d) for d in (0.25, 0.5)
    ]))
    assert sorted(_matched_measurements(record).values()) == [0.25, 0.5]


def test_matched_duplicate_cases_are_rejected_even_if_unstable():
    import pytest

    from tools.compare import _matched_measurements

    row = dict(stiffness_N_per_m=5000, droop_mm=10, stable=False)
    with pytest.raises(ValueError, match="duplicate"):
        _matched_measurements(dict(item="A-212", engine="mujoco",
                                   measurements=dict(points=[row, row])))


def test_rollup_distinguishes_teleport_and_delivery_agreement():
    from src.script.common.laws import agreement_with_isaac

    assert "differs" in agreement_with_isaac("B-220", True, True)
    assert "pose teleport" in agreement_with_isaac("B-220", True, True)
    assert "differs" in agreement_with_isaac("D2", True, True)


def test_historical_visual_reference_is_available_locally():
    from tools.isaac_adapter import load_reference

    raw = load_reference("D1-viz")
    assert raw["isaac_variant"] == "6.0.1"
    assert all(p["n_frames"] == 32 for p in raw["per_k"].values())


def test_matched_weld_normalizes_impulse_and_keeps_ramp_distinct():
    from tools.compare import _matched_measurements
    from tools.isaac_adapter import adapt

    reference = adapt("C-221")
    trial = dict(mechanism="loop", mass_kg=1, static_give_mean_m=0)
    result = dict(item="C-221", engine="gazebo", measurements=dict(
        lanes=[dict(trial, lane="impulse"), dict(trial, lane="ramp")]))
    matches = _matched_measurements(reference).keys() & _matched_measurements(result).keys()
    assert matches == {"lanes[1kg,loop,impulse].static_give_mean_m"}


def test_matched_damping_factor_and_gain_both_identify_case():
    from tools.compare import _matched_measurements

    first = dict(damping_factor=0.5, stiffness_N_per_m=5000, droop_mm=1)
    second = dict(first, stiffness_N_per_m=10000, droop_mm=2)
    record = dict(item="A-212", engine="mujoco", measurements=dict(points=[first, second]))
    assert _matched_measurements(record) == {
        "points[0.5×,5000].droop_mm": 1, "points[0.5×,10000].droop_mm": 2,
    }

def test_a212_matched_notes_scope_the_damping_claim():
    from pathlib import Path
    from tools.compare import _load, _matched_table
    from tools.isaac_adapter import adapt

    lines = []
    _matched_table(lines, adapt("A-212"), _load(Path("test/results/isaac-matched"))["A-212"],
                   {}, "A-212")
    table = "\n".join(lines)
    assert "under each damping factor" not in table
    assert "1/60 s" in table and "unstable" in table


def test_matched_visual_keys_use_physics_step():
    from tools.compare import _matched_measurements

    def keys(step):
        record = dict(item="D1-viz", engine="mujoco", measurements=dict(
            frames=[dict(k=1e4, i=0, sample_id=step, cmd_x_m=0)]))
        return _matched_measurements(record).keys()

    assert keys(1).isdisjoint(keys(60))


def test_report_preserves_the_peer_b220_teleport_agreement(tmp_path, monkeypatch):
    import json
    import sys

    from tools.compare import main

    evidence = {"trials": [
        {"configuration": "bullet-featherstone-1ms", "dt_s": 0.001,
         "lanes": [{"carrier": "static", "within_5_percent": True,
                    "relative_displacement_error": -0.01}]},
        {"configuration": "dart-1ms", "dt_s": 0.001,
         "lanes": [{"carrier": "static", "cube_displacement_m": 2.97e-6,
                    "within_5_percent": False}]},
        {"configuration": "bullet-featherstone-60hz", "dt_s": 1 / 60,
         "lanes": [{"carrier": "static", "within_5_percent": False,
                    "relative_displacement_error": -0.92}]},
    ]}
    peer = tmp_path / "peer"
    peer.mkdir()
    (peer / "B-220-teleport.json").write_text(json.dumps(evidence))
    out = tmp_path / "comparison.md"
    monkeypatch.setattr(sys, "argv", ["compare.py", "--peer", str(peer), "--peer-sha", "frozen",
                                     "--out", str(out)])
    main()
    rollup = out.read_text().split("## Roll-up", 1)[1]
    assert ("Gazebo Bullet Featherstone static pose-only teleport matches Isaac displacement "
            "within 5% at 1 ms. The default DART pose-only lane moves the cube ~3 µm (engine/solver dependent). The 60 Hz trials do not agree.") in rollup


def test_main_rejects_peer_missing_b220_teleport(tmp_path, monkeypatch):
    import sys
    import pytest

    from tools.compare import main

    out = tmp_path / "comparison.md"
    monkeypatch.setattr(sys, "argv", ["compare.py", "--peer", str(tmp_path),
                                     "--peer-sha", "frozen", "--out", str(out)])
    with pytest.raises(FileNotFoundError, match="B-220-teleport.json"):
        main()
    assert not out.exists()

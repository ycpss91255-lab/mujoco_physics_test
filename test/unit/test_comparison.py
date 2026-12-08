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


def test_peer_isaac_visual_trace_counts_recorded_frames():
    from tools.compare import _isaac_viz, _grades, _status

    raw = dict(isaac_variant="6.0.1", per_k={
        str(k): dict(stiffness=k, frames=[
            dict(i=i, back_off_mm=0, nonblack=True) for i in range(32)])
        for k in (10000, 1000000)
    })
    visual = _isaac_viz(raw)
    assert _status(_grades(visual)) == "PASS"
    assert _grades(visual)["gap"]["pass"] is None
    raw["per_k"]["10000"]["frames"][0]["nonblack"] = False
    assert _status(_grades(_isaac_viz(raw))) == "FAIL"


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

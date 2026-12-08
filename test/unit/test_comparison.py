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

from tools.compare import observation


def test_observation():
    assert observation({"predicted": 10, "observed": 9, "pass": False}) == "9 (-10.0%) ✘"
    assert observation({"pass": None, "tolerance": "missing"}) == "N/A (missing)"

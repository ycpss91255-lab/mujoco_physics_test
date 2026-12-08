"""Opt-in integration tests exercising the same entry points as the experiment runner."""
import os

import pytest

if not os.environ.get("PHYSICS_IMAGE"):
    pytest.skip("requires the pinned MuJoCo image", allow_module_level=True)

from src.script.common import experiments


@pytest.mark.parametrize("item", ["P0", "A-212", "A-227", "A-189", "A-216",
                                  "A-219", "B-215", "B-220", "B-218"])
def test_experiment(item):
    params, data = experiments.RUNNERS[item]()
    assert params["gravity"] == 9.81
    assert data
    grades = experiments.grade(item, params, data)
    failures = {row["id"] for row in grades if row["pass"] is False}
    if item == "B-218":
        # Keep the measured baseline deviation visible without relaxing the law.
        assert failures == {
            "slip_mu_1.0_v_1.2", "slip_mu_1.0_v_1.8", "slip_mu_1.0_v_2.4",
            "slip_mu_1.0_v_3", "teleport_mu_0.5_v_0.6",
        }
    else:
        assert not failures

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
    assert all(row["pass"] for row in grades if row["pass"] is not None), grades

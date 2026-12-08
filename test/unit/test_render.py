import os

import pytest

if not os.environ.get("PHYSICS_IMAGE"):
    pytest.skip("requires the MuJoCo rendering image", allow_module_level=True)

from src.script.common.render import scenario_caption


def test_caption_describes_rendered_state():
    assert "on plate" in scenario_caption("Below critical", 2.95, 3.28, 0.8)
    assert "off plate" in scenario_caption("Above critical", 3.62, 3.28, 0.1)

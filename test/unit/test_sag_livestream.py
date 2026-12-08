from pathlib import Path
import xml.etree.ElementTree as ET

from src.script.exp_sag_livestream import target_at


def test_live_sag_repeats_the_lift_and_hold():
    assert [target_at(t) for t in (0, 1, 3, 5, 6)] == [0, 0.3, 0.3, 0, 0.3]


def test_stream_model_keeps_the_a212_lane():
    model = Path("src/script/scenes/a212_livestream.xml")
    tree = ET.parse(model)
    assert tree.find(".//inertial").get("mass") == "10"
    assert tree.find(".//position").get("kp") == "5000"

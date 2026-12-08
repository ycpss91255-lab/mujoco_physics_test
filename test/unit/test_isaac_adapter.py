import pytest

from tools.isaac_adapter import adapt


@pytest.mark.parametrize(("item", "expected"), [
    ("A-212", False), ("A-227", True), ("A-189", True), ("A-216", True),
    ("A-219", False), ("B-215", True), ("B-220", True), ("B-218", True),
])
def test_isaac_pass_column(item, expected):
    result = adapt(item)
    assert result["pass"] is expected
    assert result["engine_version"] == {"isaac_sim": "6.2.0"}
    assert result["git_sha"] == "30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f"


def test_isaac_missing_lanes_and_artifacts():
    checks = {row["id"]: row for row in adapt("A-219")["laws"]}
    assert checks["drive_force_2"]["status"] == "N/A"
    assert not checks["hold_droop_0"]["pass"]
    assert not checks["low_velocity_limit"]["pass"]
    carry = {row["id"]: row for row in adapt("B-218")["laws"]}
    assert carry["teleport_control"]["status"] == "N/A"
    assert carry["critical_speed_mu_1.0"]["status"] == "N/A"


@pytest.mark.parametrize(("item","expected"), [
    ("C-221",True), ("C-229",True), ("D1",False), ("D2",False), ("#209",True), ("#94",True),
])
def test_round_two_isaac_pass_column(item, expected):
    assert adapt(item)["pass"] is expected

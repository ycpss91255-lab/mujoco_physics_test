import math

import pytest

from src.script.common import laws


def test_sag():
    assert laws.sag_mm(10, 5000) == pytest.approx(19.62)
    assert laws.slope([1, 10, 100], [100, 10, 1]) == pytest.approx(-1)


def test_serial_load():
    assert laws.supported_masses([5, 5, 5]) == [15, 10, 5]


def test_gain_units():
    assert laws.engine_gain(2, "hinge") == pytest.approx(360 / math.pi)
    assert laws.engine_gain(2, "slide") == 2
    assert laws.effective_gain(1, 0.00125) == 800


def test_tracking_reference():
    response = laws.ode_response([0.5] * 100, 1, 100, 20, 0.01)
    assert response[-1] == pytest.approx(0.5 * (1 - 11 * math.exp(-10)), abs=1e-9)


def test_effort():
    assert laws.hold_force(10, 49.05) == 49.05
    assert laws.hold_force(10, 117.72) == pytest.approx(98.1)


def test_pose():
    assert laws.pose_check(1e-9, 0, 1)["pass"]
    assert not laws.pose_check(1e-9, 0, 0)["pass"]
    assert not laws.pose_check(1e-6, 0, 1)["pass"]


def test_push():
    assert laws.push_distance(2, 1, 0.05, 0.15) == pytest.approx(1.2)


def test_carry():
    assert laws.slip(0.5, 0.5) == pytest.approx(0.0254842)
    assert laws.critical_speed(0.2, 1.1) == pytest.approx(2.077595, rel=1e-5)
    assert laws.bracket_check(2.0, 2.2, 2.1)["pass"]
    assert not laws.bracket_check(2.4, 2.5, 2.1)["pass"]


def test_probe():
    assert laws.near("travel", 0.974, 1 - laws.slip(0.5, 0.5), 0.10)["pass"]
    assert not laws.teleport_check(0.05, 1)["pass"]

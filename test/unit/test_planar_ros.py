import pytest


def test_twist_round_trip_over_ros():
    pytest.importorskip("rclpy")
    from src.script.common.planar_ros import planar_cmd_vel

    with planar_cmd_vel() as relay:
        assert relay((0.4, -0.1, 0.2)) == (0.4, -0.1, 0.2)
        assert relay((0, 0, 0)) == (0.0, 0.0, 0.0)

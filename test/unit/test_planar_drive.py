import math

import pytest

from src.script.common import laws


def test_twist_reference_integrates_straight_and_body_frame_arc():
    assert laws.integrate_twist((1, 2, 0), (0.5, 0, 0), 4) == (3, 2, 0)
    pose = laws.integrate_twist((0, 0, 0), (1, 0, 1), math.pi / 2)
    assert pose == pytest.approx((1, 1, math.pi / 2))
    assert laws.integrate_twist((1, 2, math.pi / 2), (1, 0, 0), 1,
                                body_frame=False) == pytest.approx((2, 2, math.pi / 2))


def test_planar_acceptance_fails_on_missing_and_out_of_band_evidence():
    rows = [{"case": name, "position_error_m": 0, "heading_error_rad": 0,
             "linear_error_mps": 0, "angular_error_radps": 0}
            for name in ("world_translation", "body_arc")]
    assert all(row["pass"] for row in laws.planar_drive(rows))
    assert not laws.planar_drive(rows[:1])[0]["pass"]
    rows[1]["position_error_m"] = 1
    assert any(not row["pass"] for row in laws.planar_drive(rows))

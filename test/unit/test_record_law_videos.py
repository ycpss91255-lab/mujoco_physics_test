from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.record_law_videos import CASES, case_times, values, verify_metrics


def test_all_law_items_have_video_cases():
    assert set(CASES) == {
        "P0", "A-212", "A-227", "A-216", "A-219", "A-189", "B-215", "B-218",
        "B-220", "C-221", "C-229", "D1", "D2", "D1-viz", "#209", "#94",
        "C-221-artic", "94-local", "D2-fine",
    }
    for cases in CASES.values():
        assert all(case_times(case) for case in cases)


def test_result_check_rejects_drift_and_missing_metrics():
    expected = {"travel": 1.2159, "time": 0.494}
    verify_metrics({"travel": 1.21590001, "time": 0.494}, expected)
    with pytest.raises(ValueError, match="travel"):
        verify_metrics({"travel": 1.20, "time": 0.494}, expected)
    with pytest.raises(ValueError, match="time"):
        verify_metrics({"travel": 1.2159}, expected)


def test_l2_shape_overview_and_contact_closeup_use_the_same_trial():
    overview, closeup = CASES["B-215"]
    assert closeup.trial == overview.trial
    assert closeup.start > overview.end
    assert closeup.distance < overview.distance / 2


def test_static_video_checks_luminance_at_display_precision():
    measurements = dict(
        inventory=dict(cubes=148, lights=2, cameras=1, materials=5),
        frame=dict(mean_lum=88.74538765603303),
    )
    expected = values("#209", measurements)
    measurements["frame"]["mean_lum"] = 88.75132245529515
    verify_metrics(values("#209", measurements), expected)
    measurements["frame"]["mean_lum"] = 88.76
    with pytest.raises(ValueError, match="luminance"):
        verify_metrics(values("#209", measurements), expected)


def test_fine_carry_video_covers_three_stable_motion_lanes():
    from tools.record_law_videos import CASES, case_times

    cases = CASES["D2-fine"]
    assert [case.trial for case in cases] == [0, 1, 2]
    assert all(len(case_times(case)) == 300 for case in cases)

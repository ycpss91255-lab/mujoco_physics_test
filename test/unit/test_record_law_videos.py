from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.record_law_videos import CASES, FPS, frame_ticks, verify_metrics


def test_all_law_items_have_video_cases():
    assert set(CASES) == {
        "P0", "A-212", "A-227", "A-216", "A-219", "A-189", "B-215", "B-218",
        "B-220", "C-221", "C-229", "D1", "D2", "D1-viz", "#209", "#94",
    }
    for cases in CASES.values():
        assert 5 <= sum(case.seconds for case in cases) <= 20


def test_slow_motion_repeats_physics_steps_and_includes_boundaries():
    ticks = frame_ticks(0.1, 0.2, 2, dt=0.01)
    assert len(ticks) == 2 * FPS
    assert (ticks[0], ticks[-1]) == (10, 20)
    assert ticks == sorted(ticks)
    assert len(set(ticks)) == 11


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

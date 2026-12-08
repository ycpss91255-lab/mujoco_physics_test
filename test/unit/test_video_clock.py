from fractions import Fraction

from tools.record_law_videos import frame_times


def test_video_clock_at_physics_rate():
    stamps = frame_times(0, 2)
    assert len(stamps) == 2 * 60
    assert stamps == [Fraction(frame, 60) for frame in range(120)]


def test_video_clock_with_non_aligned_start():
    stamps = frame_times(0.001, 1)
    assert len(stamps) == 60
    assert stamps[0] == Fraction(1, 1000)
    assert all(b - a == Fraction(1, 60) for a, b in zip(stamps, stamps[1:]))

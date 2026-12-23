import pytest


def test_push_pairs_decimated_contact_steps(monkeypatch):
    pytest.importorskip("mujoco")
    from src.script.common import interaction

    def trial(*args, with_cube=True, contact_forces=None, **kwargs):
        if with_cube and contact_forces is not None:
            contact_forces.update({2: 4.0, 21: 5.0})
        return {"dt_s": 0.001}, {}, list(range(30)) if with_cube else [-1] * 30, 12, 20

    monkeypatch.setattr(interaction, "trial", trial)
    point = interaction.push_point(10000, "FF")
    assert "contact_series" in point
    series = point["contact_series"]
    assert series["sweep_ticks"] == [2, 11, 20, 21]
    assert series["control_lag_mm"] == [-1] * 4
    assert series["cube_lag_mm"] == [2, 11, 20, 21]
    assert series["contact_normal_force_N"] == [4, 0, 0, 5]
    assert series["steady_window_s"] == pytest.approx([1.012, 1.020])
    assert series["predicted_lag_mm"] == 0

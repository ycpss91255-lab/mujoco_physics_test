import pytest


def test_floating_multibody_follows_anchor():
    pytest.importorskip("mujoco")
    from src.script.common.coexistence import weld_trial

    result = weld_trial("artic", 10, False, 1 / 60, reference={
        "warmup_steps": 90, "motion_steps": 240, "anchor_speed_mps": 0.5,
    })
    assert result["stable"]
    assert result["static_give_mean_m"] > 0
    assert result["follow_ratio"] == pytest.approx(1, abs=.03)
    assert result["internal_give_max_m"] < 1e-10

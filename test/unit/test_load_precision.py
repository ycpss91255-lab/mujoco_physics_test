
from src.script.common import laws


def test_grades_external_load_at_both_gains():
    rows = [{"stiffness": k, "droop_mm": 1000 * 10.1 * 9.81 / k,
             "contact_force_N": 98.1} for k in (1e5, 5e3)]
    assert all(check["pass"] for check in laws.load_precision(rows))
    assert laws.load_precision(rows[:1])[0]["pass"] is False
    rows[0]["contact_force_N"] = 0
    assert any(not check["pass"] for check in laws.load_precision(rows))


def test_payload_gap_tracks_separation_and_settled_penetration():
    import pytest

    pytest.importorskip("mujoco")
    from src.script.exp_drive_precision_load import trial

    point, samples = trial(1e5, None)
    assert samples[0].get("payload_gap_mm") == pytest.approx(2.0)
    assert samples[0]["payload_gap_t_s"] == 0.0
    assert samples[0]["payload_normal_force_N"] == 0.0
    assert point["ideal_payload_gap_mm"] == 0.0
    assert point["steady_payload_gap_mm"] < 0
    assert samples[-1]["payload_gap_mm"] == pytest.approx(point["steady_payload_gap_mm"])
    assert samples[-1]["payload_normal_force_N"] == pytest.approx(98.1)


def test_grades_soft_contact_gap_at_both_gains():
    from src.script.common.load_contact import load_checks
    import pytest

    rows = [dict(stiffness=k, droop_mm=laws.sag_mm(10.1, k), contact_force_N=98.1,
                 steady_payload_gap_mm=gap) for k, gap in ((1e5, -4.96), (5e3, -4.8))]
    gaps = [check for check in load_checks(rows) if check["id"].startswith("payload_gap_")]
    assert len(gaps) == 2
    assert [check["predicted"] for check in gaps] == pytest.approx([-4.95405, -4.95405])
    assert [check["pass"] for check in gaps] == [True, False]

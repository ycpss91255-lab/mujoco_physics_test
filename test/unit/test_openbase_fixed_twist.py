from src.script.exp_openbase_fixed_twist import checks




def test_vertical_drift_check_rejects_gravity_compensation_regression():
    rows = [
        dict(case="gravity_on", position_error_m=0, heading_error_rad=0,
             linear_error_mps=0, angular_error_radps=0, peak_vz_error_mps=0,
             peak_z_error_m=0),
        dict(case="gravity_compensated", position_error_m=0, heading_error_rad=0,
             linear_error_mps=0, angular_error_radps=0, peak_vz_error_mps=0.16,
             peak_z_error_m=0.32),
        dict(case="lateral_and_yaw", position_error_m=0, heading_error_rad=0,
             linear_error_mps=0, angular_error_radps=0, peak_vz_error_mps=0,
             peak_z_error_m=0),
    ]
    verdicts = {row["id"]: row["pass"] for row in checks(rows)}
    assert verdicts.get("gravity_compensated.vertical") is False
    assert verdicts.get("gravity_on.vertical") is True
    rows[1].update(peak_vz_error_mps=0, peak_z_error_m=0)
    assert all(row["pass"] for row in checks(rows))


def test_staged_openbase_tracks_fixed_twist():
    import pytest

    from src.script.exp_openbase_fixed_twist import CASES, local_model, trial

    try:
        path = local_model()
    except FileNotFoundError as error:
        pytest.skip(str(error))
    rows = [trial(path, case)[0] for case in CASES]
    assert all(row["mesh_count"] >= 3 and row["passive_hinges"] >= 3 for row in rows)
    assert all(row["base_mass_kg"] == pytest.approx(0.07862944645) for row in rows)
    assert all(row["contact_steps"] == 0 for row in rows)
    assert all(row["pass"] for row in checks(rows)), rows

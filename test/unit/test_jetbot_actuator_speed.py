import pytest

from src.script.exp_jetbot_actuator_speed import DT, Drive, contact_controls, expected_contact_outcome, metrics, model_path, trial, wheel_contact_windows


def test_rise_uses_late_plateau_and_reports_unreached_command():
    samples = [(0, 0, 0), (1, 1, 2), (2, 5, 4), (3, 5, 5)]
    summary = metrics(samples, window=1)
    assert summary["tail_mean_rad_s"] == [5, 5]
    assert summary["rise_10_to_90_s"] == [1, 2]
    assert summary["first_at_90_percent_command_s"] == [None, None]


def test_local_jetbot_affine_drive_matches_velocity_servo():
    path = model_path()
    if not path.is_file():
        pytest.skip("needs local models: converted/jetbot-4.2.xml")
    pytest.importorskip("mujoco")
    drive = Drive(0, 0.02, 0.3)
    velocity = trial(path, drive, "velocity", "Newton", "air", 0.1, duration=1)
    general = trial(path, drive, "general", "Newton", "air", 0.1, duration=1)
    assert velocity["trace"] == general["trace"]
    first_step = velocity["trace"][1]
    assert first_step[0] == pytest.approx(DT)
    assert first_step[5:7] == pytest.approx([0.2, 0.2])
    assert velocity["peak_contacts"] == 0
    assert velocity["summary"]["tail_mean_rad_s"][0] > 0
    ground = trial(path, drive, "velocity", "Newton", "ground", 0.1, duration=0.1)
    assert ground["initial_contacts"] > 0


@pytest.mark.parametrize("early, late, up_z, expected", [
    (3000, 3000, 0.99, True),
    (2999, 3000, 0.99, False),
    (3000, 0, 0.99, False),
    (3000, 3000, -1, False),
])
def test_ground_attainment_requires_wheel_contact_in_both_windows_and_upright_chassis(
    early, late, up_z, expected
):
    row = {
        "load": "ground",
        "initial_contacts": 3,
        "peak_contacts": 3,
        "min_chassis_up_z": up_z,
        "wheel_contact_windows": [
            {"observed_steps": 3000, "expected_steps": 3000, "both_wheels_steps": early},
            {"observed_steps": 3000, "expected_steps": 3000, "both_wheels_steps": late},
        ],
    }
    assert contact_controls(row) is expected


def test_wheel_contact_window_excludes_step_at_lower_boundary():
    trace = [[tick * DT, *([0] * 9), 2] for tick in range(24001)]
    assert [window["observed_steps"] for window in wheel_contact_windows(trace)] == [3000, 3000]


@pytest.mark.parametrize("profile, armature, valid, up_z, any_wheel_steps, expected", [
    ("drivepid", 0, True, 1, 3000, True),
    ("drivepid", 0, False, 1, 2795, False),
    ("drivepid", 0.1, False, 1, 2795, True),
    ("drivepid_uncapped", 0.1, False, -1, 0, False),
    ("usd", 0.1, False, -1, 0, True),
    ("usd", 0.1, False, -1, 2795, False),
])
def test_ground_sweep_checks_expected_outcomes(profile, armature, valid, up_z, any_wheel_steps, expected):
    row = {
        "profile": profile, "armature": armature, "load": "ground", "failure": None,
        "initial_contacts": 3, "contact_controls_pass": valid, "min_chassis_up_z": up_z,
        "peak_chassis_z_m": 34.76 if up_z < 0 else 0.034,
        "wheel_contact_windows": [
            {"observed_steps": 3000, "expected_steps": 3000, "any_wheel_steps": any_wheel_steps,
             "both_wheels_steps": any_wheel_steps},
        ] * 2,
    }
    assert expected_contact_outcome(row) is expected


def test_ground_friction_sweep():
    from src.script.exp_jetbot_actuator_speed import cases

    lanes = [case[4:] for case in cases() if case[:4] == ("drivepid", "Newton", "ground", "velocity")]
    assert sorted(lanes) == [(0, mu) for mu in (0.01, 0.05, 0.1, 0.25, 0.5, 1)] + [(0.1, 0.5), (0.1, 1)]


def test_local_ground_friction_at_contacts():
    from src.script.exp_jetbot_actuator_speed import CASTERS, DRIVES, WHEELS, build_model

    if not model_path().is_file():
        pytest.skip("needs local models: converted/jetbot-4.2.xml")
    mujoco = pytest.importorskip("mujoco")
    model = build_model(model_path(), DRIVES["drivepid"], "velocity", "Newton", "ground", 0, 0.25)
    data = mujoco.MjData(model)
    model.opt.disableflags |= mujoco.mjtDisableBit.mjDSBL_ACTUATION
    mujoco.mj_step(model, data, nstep=600)
    wheels = {model.geom(f"{wheel}_collision").id for wheel in WHEELS}
    casters = {model.geom(name).id for name in CASTERS}
    touching = set()
    for contact in data.contact:
        for geom in contact.geom:
            if geom in wheels or geom in casters:
                touching.add(geom)
                mu = 1.0 if geom in wheels else 0.25
                assert contact.friction[:2] == pytest.approx([mu, mu])
    assert wheels <= touching
    assert touching & casters


@pytest.mark.parametrize("steps, expected", [(3000, True), (2999, False), (0, False)])
def test_reduced_friction_requires_continuous_contact(steps, expected):
    row = {
        "profile": "drivepid", "armature": 0, "ground_mu": 0.01, "load": "ground",
        "failure": None, "initial_contacts": 3, "min_chassis_up_z": 1,
        "wheel_contact_windows": [
            {"observed_steps": 3000, "expected_steps": 3000, "both_wheels_steps": n}
            for n in (3000, steps)
        ],
    }
    row["contact_controls_pass"] = contact_controls(row)
    assert row["contact_controls_pass"] is expected
    assert expected_contact_outcome(row) is expected

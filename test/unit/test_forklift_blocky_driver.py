import pytest

from src.script import exp_forklift_blocky_driver as driver


def test_command_cycle_matches_carry_and_withdrawal_distances():
    commands = list(driver.commands())
    assert len(commands) == 32 * 60
    carry = [command for command in commands if command.phase == "carry"]
    assert len(carry) == 8 * 60
    assert sum(command.twist[0] / 60 for command in carry) == pytest.approx(-2)
    assert {command.lift for command in carry} == {0.4}
    assert commands[-1].phase == "settle"
    assert commands[-1].lift == 0


def test_driver_requires_local_conversion(monkeypatch, tmp_path, capsys):
    monkeypatch.setenv("ISAAC_TEST_MODELS", str(tmp_path))
    output = tmp_path / "166.json"
    assert driver.main(["--out", str(output)]) == 77
    assert "needs local models" in capsys.readouterr().out
    assert not output.exists()


def test_staged_model_carries_and_releases_pallet():
    path = driver.model_path()
    if not path.is_file():
        pytest.skip("needs local models (forklift_blocky conversion)")
    pytest.importorskip("mujoco")
    measurements, checks = driver.trial(path, lambda twist, lift: (twist, lift))
    assert all(check["pass"] for check in checks), checks
    assert measurements["carry_peak_slip_m"] < 0.02
    assert measurements["final_placement_error_m"] < 0.03

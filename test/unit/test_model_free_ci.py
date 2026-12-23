import subprocess
import sys


def test_model_free_runner_entry_point():
    result = subprocess.run(
        [sys.executable, "-m", "src.script.run_model_free", "--help"],
        capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stderr
    assert "--out-dir" in result.stdout


def test_every_driver_is_classified():
    from pathlib import Path
    from src.script import run_model_free as runner

    drivers = {path.stem for pattern in ("exp_*.py", "probe_*.py")
               for path in Path("src/script").glob(pattern)}
    assert drivers == {driver for _, driver, *_ in runner.MODEL_FREE} | set(runner.LOCAL_MODELS)
    assert {"exp_planar_drive --openbase", "exp_modela_stability --local-model"} <= set(runner.LOCAL_VARIANTS)


def test_only_known_d1_deviations_are_accepted():
    import json
    from pathlib import Path
    from src.script import run_model_free as runner

    payload = json.loads(Path("test/results/D1.json").read_text())
    assert runner.accepted("D1", payload, 1)
    assert not runner.accepted("D1", payload, 2)
    payload["laws"][0]["pass"] = None
    assert not runner.accepted("D1", payload, 1)
    payload["laws"][0]["pass"] = False
    assert not runner.accepted("D1", payload, 1)

import os
import subprocess
import sys

import pytest


@pytest.mark.parametrize("name", ["exp_planar_drive", "exp_drive_precision_load"])
@pytest.mark.parametrize("as_module", [False, True])
def test_experiment_cli_resolves_imports(name, as_module, tmp_path):
    for dependency in ("mujoco", "numpy"):
        (tmp_path / f"{dependency}.py").touch()
    invocation = ["-m", f"src.script.{name}"] if as_module else [f"src/script/{name}.py"]
    completed = subprocess.run(
        [sys.executable, *invocation, "--help"],
        env={**os.environ, "PYTHONPATH": str(tmp_path)},
        capture_output=True,
        text=True,
    )
    assert completed.returncode == 0, completed.stderr
    assert "--out" in completed.stdout

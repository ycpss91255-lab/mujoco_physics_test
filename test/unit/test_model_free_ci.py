import subprocess
import sys


def test_model_free_runner_entry_point():
    result = subprocess.run(
        [sys.executable, "-m", "src.script.run_model_free", "--help"],
        capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stderr
    assert "--out-dir" in result.stdout

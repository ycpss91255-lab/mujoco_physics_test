import os
from pathlib import Path
import subprocess

import pytest


@pytest.mark.parametrize(("mode", "item"), [("D1", "D1-viz"), ("B-218", "B-218")])
def test_demo_uses_simulation_clock_recorder(tmp_path, mode, item):
    root = tmp_path / "repo"
    script = root / "script" / "ci" / "record_demo.sh"
    script.parent.mkdir(parents=True)
    script.write_bytes(Path("script/ci/record_demo.sh").read_bytes())
    commands = {
        "git": 'printf "%s\\n" fake-sha',
        "docker": 'printf "%s\\n" "$@"',
    }
    for command, source in commands.items():
        fake = tmp_path / command
        fake.write_text("#!/bin/sh\n" + source + "\n")
        fake.chmod(0o755)
    env = dict(os.environ, PATH=f"{tmp_path}:{os.environ['PATH']}")
    completed = subprocess.run(
        ["bash", str(script), mode], env=env, capture_output=True, text=True,
    )
    assert "-m tools.record_law_videos" in completed.stdout
    assert f"\n{item}\n" in completed.stdout
    assert completed.returncode == 0, completed.stderr

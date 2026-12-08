import os
from pathlib import Path
import subprocess


def test_d1_demo_invokes_the_visual_driver(tmp_path):
    root = tmp_path / "repo"
    script = root / "script" / "ci" / "record_demo.sh"
    script.parent.mkdir(parents=True)
    script.write_bytes(Path("script/ci/record_demo.sh").read_bytes())
    for command, source in (("git", 'printf "%s\\n" fake-sha'),
                            ("docker", 'printf "%s\\n" "$@"')):
        fake = tmp_path / command
        fake.write_text("#!/bin/sh\n" + source + "\n")
        fake.chmod(0o755)
    env = dict(os.environ, PATH=f"{tmp_path}:{os.environ['PATH']}")
    completed = subprocess.run(["bash",str(script),"D1"],env=env,check=True,
                               capture_output=True,text=True)
    assert "--mode\nviz" in completed.stdout
    assert ".demo-artifacts/demo.mp4" in completed.stdout

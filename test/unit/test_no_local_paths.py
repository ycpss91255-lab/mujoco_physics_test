import os
from pathlib import Path
import re
import subprocess


ROOT = Path(__file__).resolve().parents[2]
SYNCED_DOCS = {
    "doc/EXPERIMENT_COVERAGE.md",
    "doc/SIM_DIFFERENCES.md",
}
PUBLIC_IMAGES = {"jrottenberg/ffmpeg:7.1-ubuntu"}
LOCAL_PATH = re.compile(r"/" r"home/[^/\s<>]+/|/tmp/" r"claude")
NAMESPACED_IMAGE = re.compile(
    r"(?<![\w./-])[a-z0-9][a-z0-9_.-]*/[a-z0-9][a-z0-9_.-]*:"
    r"[\w][\w.-]*(?![\w./:-])"
)


def test_tracked_text_has_no_local_paths_or_image_tags():
    tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
    violations = []
    for name in map(os.fsdecode, tracked.split(b"\0")[:-1]):
        if name in SYNCED_DOCS:
            continue
        data = (ROOT / name).read_bytes()
        if b"\0" in data:
            continue
        for number, line in enumerate(data.decode("utf-8", errors="replace").splitlines(), 1):
            if LOCAL_PATH.search(line):
                violations.append(f"{name}:{number}: local path")
            if any(
                not match.group().startswith("local/") and match.group() not in PUBLIC_IMAGES
                for match in NAMESPACED_IMAGE.finditer(line)
            ):
                violations.append(f"{name}:{number}: namespaced image tag")

    assert not violations, "\n" + "\n".join(violations)

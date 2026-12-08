import argparse
import sys
from itertools import zip_longest
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen


REPOS = ("isaac_physics_test", "mujoco_physics_test", "gazebo_physics_test")
REPORT = "doc/SIM_DIFFERENCES.md"
BASE = "https://raw.githubusercontent.com/ycpss91255-lab"


def fetch_main(url):
    with urlopen(url, timeout=15) as response:
        return response.read()


def check(repo, path, fetch=fetch_main):
    try:
        local = path.read_bytes()
    except OSError as error:
        print(f"{repo}: could not read {path}: {error}", file=sys.stderr)
        return 1

    failed = False
    for peer in REPOS:
        if peer == repo:
            continue
        try:
            remote = fetch(f"{BASE}/{peer}/main/{REPORT}")
        except (URLError, OSError) as error:
            print(f"{peer}: could not fetch main/{REPORT}: {error}", file=sys.stderr)
            failed = True
            continue
        if remote == local:
            continue
        local_lines = local.splitlines(keepends=True)
        remote_lines = remote.splitlines(keepends=True)
        for number, (left, right) in enumerate(zip_longest(local_lines, remote_lines), 1):
            if left != right:
                print(f"{peer}: first differing line {number} (local {left!r}, peer {right!r})",
                      file=sys.stderr)
                break
        failed = True
    return int(failed)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("repo", choices=REPOS)
    args = parser.parse_args()
    sys.exit(check(args.repo, Path(__file__).resolve().parents[1] / REPORT))

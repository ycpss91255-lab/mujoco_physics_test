import argparse
import json
import os
import sys
from itertools import zip_longest
from pathlib import Path
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


REPOS = ("isaac_physics_test", "mujoco_physics_test", "gazebo_physics_test")
REPORT = "doc/SIM_DIFFERENCES.md"
OWNER = "ycpss91255-lab"
BASE = f"https://raw.githubusercontent.com/{OWNER}"
API = f"https://api.github.com/repos/{OWNER}"


def fetch_main(url):
    with urlopen(url, timeout=15) as response:
        return response.read()


def api_items(url, **parameters):
    headers = {"Accept": "application/vnd.github+json"}
    if token := os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    url = f"{url}?{urlencode(dict(parameters, per_page=100))}"
    while url:
        with urlopen(Request(url, headers=headers), timeout=15) as response:
            yield from json.load(response)
            url = next(
                (link.split(";", 1)[0].strip()[1:-1]
                 for link in response.headers.get("Link", "").split(",")
                 if 'rel="next"' in link),
                None,
            )


def open_pulls(peer, head):
    filters = {"state": "open", "head": f"{OWNER}:{head}"} if head else {
        "state": "open", "base": "main",
    }
    return api_items(f"{API}/{peer}/pulls", **filters)


def pull_files(peer, number):
    return api_items(f"{API}/{peer}/pulls/{number}/files")


def matching_head(peer, head, pulls):
    for pull in pulls(peer, head):
        source = pull["head"]
        if source["ref"] == head and (source["repo"] or {}).get("full_name") == f"{OWNER}/{peer}":
            return source["sha"]
    return "main"


def matching_update(peer, local, fetch, pulls, files):
    for pull in pulls(peer, None):
        number = pull["number"]
        changed = any(
            item["filename"] == REPORT and item["status"] != "removed"
            for item in files(peer, number)
        )
        if changed and fetch(f"{BASE}/{peer}/{pull['head']['sha']}/{REPORT}") == local:
            return number
    return None


def check(repo, path, fetch=fetch_main, *, head=None, in_flight=False,
          pulls=open_pulls, files=pull_files):
    try:
        local = path.read_bytes()
    except OSError as error:
        print(f"{repo}: could not read {path}: {error}", file=sys.stderr)
        return 1

    failed = False
    for peer in REPOS:
        if peer == repo:
            continue
        ref = "main"
        try:
            if head:
                ref = matching_head(peer, head, pulls)
            remote = fetch(f"{BASE}/{peer}/{ref}/{REPORT}")
            if remote == local:
                continue
            if in_flight and not head:
                if number := matching_update(peer, local, fetch, pulls, files):
                    print(f"{peer}: main differs; identical report in open PR #{number}", file=sys.stderr)
                    continue
        except (URLError, OSError, ValueError) as error:
            print(f"{peer}: could not fetch comparison for {ref}/{REPORT}: {error}", file=sys.stderr)
            failed = True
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
    parser.add_argument("--head")
    parser.add_argument("--in-flight", action="store_true")
    args = parser.parse_args()
    sys.exit(check(args.repo, Path(__file__).resolve().parents[1] / REPORT,
                   head=args.head, in_flight=args.in_flight))

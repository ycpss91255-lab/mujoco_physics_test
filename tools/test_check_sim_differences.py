import io
import os
import re
import subprocess
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from tempfile import TemporaryDirectory
from textwrap import dedent
from urllib.error import HTTPError

from check_sim_differences import check


class SyncTest(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.report = Path(directory.name) / "SIM_DIFFERENCES.md"
        self.report.write_bytes(b"one\ntwo\n")

    def run_check(self, fetch, **options):
        output = io.StringIO()
        with redirect_stderr(output):
            status = check("isaac_physics_test", self.report, fetch, **options)
        return status, output.getvalue()

    def test_matches_both_peer_main_branches(self):
        urls = []

        def fetch(url):
            urls.append(url)
            return self.report.read_bytes()

        self.assertEqual(self.run_check(fetch), (0, ""))
        self.assertEqual(urls, [
            f"https://raw.githubusercontent.com/ycpss91255-lab/{peer}/main/doc/SIM_DIFFERENCES.md"
            for peer in ("mujoco_physics_test", "gazebo_physics_test")
        ])

    def test_reports_both_peers_and_first_differing_line(self):
        def fetch(url):
            return b"one\nnew\nthird\n" if "mujoco" in url else b"one\ntwo"

        status, output = self.run_check(fetch)
        self.assertEqual(status, 1)
        self.assertIn("mujoco_physics_test: first differing line 2", output)
        self.assertIn("gazebo_physics_test: first differing line 2", output)

    def test_reports_missing_peer_and_continues(self):
        def fetch(url):
            if "mujoco" in url:
                raise HTTPError(url, 404, "Not Found", None, None)
            return b"one\n"

        status, output = self.run_check(fetch)
        self.assertEqual(status, 1)
        self.assertIn("mujoco_physics_test: could not fetch", output)
        self.assertIn("gazebo_physics_test: first differing line 2", output)

    def test_ci_rollup_rejects_diverged_report(self):
        status, output = self.run_check(lambda url: b"one\nchanged\n")
        self.assertEqual(status, 1)
        self.assertIn("first differing line 2", output)

        root = Path(__file__).resolve().parents[1]
        workflow = (root / ".github/workflows/ci.yaml").read_text()
        sync_job, rollup = workflow.split("  ci-rollup:\n", 1)
        sync_job = sync_job.split("  sim-differences-sync:\n", 1)[1]
        needs = re.search(r"^    needs: \[(.+)\]$", rollup, re.MULTILINE)[1].split(", ")
        self.assertEqual(
            ("continue-on-error: true" in sync_job, "sim-differences-sync" in needs),
            (False, True),
            "A divergent report must fail the sync job and reach ci-rollup",
        )
        self.assertIn("    if: always()\n", rollup)
        rollup_command = dedent(rollup.split("        run: |\n", 1)[1])
        for sync_result, expected in (("failure", 1), ("success", 0)):
            with self.subTest(sync_result=sync_result):
                results = " ".join(
                    sync_result if job == "sim-differences-sync" else "success"
                    for job in needs
                )
                result = subprocess.run(
                    ["bash", "-e", "-c", rollup_command],
                    cwd=root,
                    env={**os.environ, "RESULTS": results},
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(result.returncode, expected, result.stdout + result.stderr)

    def test_same_name_open_peer_branch_takes_precedence(self):
        for remote, expected in ((b"one\ntwo\n", 0), (b"one\nchanged\n", 1)):
            with self.subTest(expected=expected):
                def fetch(url):
                    self.assertNotIn("/main/", url)
                    return remote

                status, output = self.run_check(
                    fetch, head="docs/shared",
                    pulls=lambda peer, head: [self.pull(peer, head)],
                )
                self.assertEqual(status, expected)
                if expected:
                    self.assertIn("first differing line 2", output)

    def test_missing_same_name_peer_branch_falls_back_to_main(self):
        def fetch(url):
            self.assertIn("/main/", url)
            return self.report.read_bytes()

        self.assertEqual(self.run_check(
            fetch, head="docs/shared", pulls=lambda peer, head: [],
        ), (0, ""))

    def test_main_mismatch_passes_only_with_matching_report_change(self):
        for changed, matching, expected in (
            (True, True, 0), (False, True, 1), (True, False, 1),
        ):
            with self.subTest(changed=changed, matching=matching):
                def fetch(url):
                    if "/main/" not in url and matching:
                        return self.report.read_bytes()
                    return b"one\nchanged\n"

                status, output = self.run_check(
                    fetch, in_flight=True,
                    pulls=lambda peer, head: [self.pull(peer, "docs/shared")],
                    files=lambda peer, number: (
                        [{"filename": "doc/SIM_DIFFERENCES.md", "status": "modified"}]
                        if changed else [{"filename": "README.md", "status": "modified"}]
                    ),
                )
                self.assertEqual(status, expected)
                self.assertIn("open PR #12" if expected == 0 else "first differing line 2", output)

    def test_main_drift_with_no_open_peer_pr_still_fails(self):
        status, output = self.run_check(
            lambda url: b"one\nchanged\n", in_flight=True,
            pulls=lambda peer, head: [],
        )
        self.assertEqual(status, 1)
        self.assertIn("first differing line 2", output)

    def pull(self, peer, head):
        return {
            "number": 12,
            "head": {
                "ref": head, "sha": "a" * 40,
                "repo": {"full_name": f"ycpss91255-lab/{peer}"},
            },
        }

    def test_missing_local_report_fails(self):
        self.report.unlink()
        status, output = self.run_check(lambda url: self.fail("unexpected fetch"))
        self.assertEqual(status, 1)
        self.assertIn("isaac_physics_test: could not read", output)


if __name__ == "__main__":
    unittest.main()
